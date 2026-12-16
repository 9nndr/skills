"""In-process structured event bus for lifecycle, state, and audit events.

The EDA skill is a multi-step harness (router -> sub-agents -> synthesis ->
quality gates). To keep it observable without coupling steps together, every
phase publishes structured events to a single :class:`EventBus`. Subscribers
(loggers, metrics collectors, state snapshotter, audit recorder) react without
the producer knowing about them.

Design notes
------------
* Pure-Python, synchronous, single-process. No external broker dependency.
* Events are immutable :class:`Event` dataclasses with a monotonic sequence id,
  an ISO-8601 timestamp, a typed ``kind``, a ``source`` (skill name), an optional
  ``payload`` mapping, and an optional ``correlation_id`` to thread a request.
* Subscribers are plain callables ``(Event) -> None``; raising inside a
  subscriber logs the error and continues (fault isolation) so one bad
  subscriber cannot break the harness.
* :class:`NullEventBus` is a no-op implementation used when the
  ``EDA_EMIT_EVENTS`` feature flag is off, keeping call sites unchanged.
"""

from __future__ import annotations

import logging
import threading
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Protocol

logger = logging.getLogger(__name__)

# Well-known event kinds emitted across the harness lifecycle.
EVENT_KINDS = (
    "harness.start",
    "harness.end",
    "phase.start",
    "phase.end",
    "phase.error",
    "skill.invoke",
    "skill.result",
    "gate.check",
    "gate.failed",
    "state.snapshot",
    "llm.call",
    "llm.fallback",
    "knowledge.update",
    "dataset.loaded",
)


@dataclass(frozen=True)
class Event:
    """An immutable structured event."""

    kind: str
    source: str
    sequence: int
    timestamp: str
    payload: Mapping[str, Any] = field(default_factory=dict)
    correlation_id: str | None = None

    def as_dict(self) -> dict[str, Any]:
        return {
            "kind": self.kind,
            "source": self.source,
            "sequence": self.sequence,
            "timestamp": self.timestamp,
            "payload": dict(self.payload),
            "correlation_id": self.correlation_id,
        }


class Subscriber(Protocol):
    def __call__(self, event: Event) -> None: ...


class EventBus:
    """Thread-safe, monotonic, fault-isolated publish/subscribe bus."""

    def __init__(self, clock: Callable[[], datetime] | None = None) -> None:
        self._clock = clock or _utcnow
        self._subscribers: list[Subscriber] = []
        self._lock = threading.RLock()
        self._sequence = 0
        self._history: list[Event] = []
        self._record_history: bool = True

    # -- subscription -----------------------------------------------------
    def subscribe(self, subscriber: Subscriber) -> Callable[[], None]:
        """Register ``subscriber``; return an unsubscribe callable."""
        with self._lock:
            self._subscribers.append(subscriber)

        def _unsubscribe() -> None:
            with self._lock:
                if subscriber in self._subscribers:
                    self._subscribers.remove(subscriber)

        return _unsubscribe

    # -- publishing -------------------------------------------------------
    def publish(
        self,
        kind: str,
        source: str,
        payload: Mapping[str, Any] | None = None,
        correlation_id: str | None = None,
    ) -> Event:
        """Publish an event and dispatch to all subscribers (fault-isolated)."""
        with self._lock:
            self._sequence += 1
            seq = self._sequence
        event = Event(
            kind=kind,
            source=source,
            sequence=seq,
            timestamp=self._clock().isoformat(),
            payload=dict(payload or {}),
            correlation_id=correlation_id,
        )
        if self._record_history:
            with self._lock:
                self._history.append(event)

        for subscriber in list(self._subscribers):
            try:
                subscriber(event)
            except Exception:  # noqa: BLE001 - fault isolation by design
                logger.exception("Event subscriber failed for event %s", event.kind)
        return event

    # -- introspection ----------------------------------------------------
    def history(self) -> list[Event]:
        with self._lock:
            return list(self._history)

    def history_by_kind(self, kind: str) -> list[Event]:
        return [e for e in self.history() if e.kind == kind]

    def reset(self) -> None:
        with self._lock:
            self._history.clear()
            self._sequence = 0
            self._subscribers.clear()


class NullEventBus:
    """No-op event bus used when event emission is disabled.

    Implements the same surface as :class:`EventBus` so call sites do not need
    conditionals. ``publish`` still returns an :class:`Event` for API parity
    but does not dispatch or record history.
    """

    def __init__(self, clock: Callable[[], datetime] | None = None) -> None:
        self._clock = clock or _utcnow

    def subscribe(self, subscriber: Subscriber) -> Callable[[], None]:
        def _noop() -> None:
            return None

        return _noop

    def publish(
        self,
        kind: str,
        source: str,
        payload: Mapping[str, Any] | None = None,
        correlation_id: str | None = None,
    ) -> Event:
        return Event(
            kind=kind,
            source=source,
            sequence=0,
            timestamp=self._clock().isoformat(),
            payload=dict(payload or {}),
            correlation_id=correlation_id,
        )

    def history(self) -> list[Event]:
        return []

    def history_by_kind(self, kind: str) -> list[Event]:
        return []

    def reset(self) -> None:
        return None


def logging_subscriber(log: logging.Logger | None = None) -> Subscriber:
    """A subscriber that emits structured one-line log records."""

    log = log or logger

    def _on_event(event: Event) -> None:
        log.info(
            "event seq=%s kind=%s source=%s correlation_id=%s payload=%s",
            event.sequence,
            event.kind,
            event.source,
            event.correlation_id,
            event.payload,
        )

    return _on_event


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


_default_bus: EventBus | NullEventBus | None = None


def get_default_bus() -> EventBus | NullEventBus:
    """Return a process-wide default bus, respecting the emit-events flag."""
    global _default_bus
    if _default_bus is None:
        from config import get_settings

        settings = get_settings()
        if settings.flags.emit_events:
            bus: EventBus | NullEventBus = EventBus()
            bus.subscribe(logging_subscriber(logging.getLogger(settings.skill_slug)))
        else:
            bus = NullEventBus()
        _default_bus = bus
    return _default_bus
