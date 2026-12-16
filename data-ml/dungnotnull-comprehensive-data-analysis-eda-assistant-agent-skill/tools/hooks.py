"""Lifecycle hooks, state synchronization, and event emission for the EDA harness.

This module implements the "hooks" half of the skill's specialized system
elements:

* :class:`LifecycleHooks` -- pre/post callbacks around every skill invocation,
  used for instrumentation, gating, retry, and graceful-fallback decisions.
* :class:`StateStore` -- a thread-safe shared scratchpad that lets sub-agents
  read upstream outputs and write their own, with snapshots emitted to the
  event bus for auditing. This is the *state synchronization* mechanism.
* :class:`HarnessContext` -- a small carrier that threads the event bus,
  state store, hooks, and settings through a single run.

Hooks are ordinary callables. They are fault-isolated: a failing pre-hook can
*abort* a stage by returning ``("abort", reason)``; a failing post-hook logs
and continues so it cannot corrupt results.
"""

from __future__ import annotations

import logging
import threading
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any, Protocol

from config import Settings, get_settings
from tools.event_bus import Event, get_default_bus

logger = logging.getLogger(__name__)

# A hook returns either None (continue) or ("abort", reason) (block the stage).
AbortSignal = tuple[str, str]
HookOutcome = None | AbortSignal
PreHook = Callable[[str, Mapping[str, Any]], HookOutcome]
PostHook = Callable[[str, Any, Mapping[str, Any]], None]


class _EventBusLike(Protocol):
    def publish(
        self,
        kind: str,
        source: str,
        payload: Mapping[str, Any] | None = None,
        correlation_id: str | None = None,
    ) -> Event: ...


@dataclass
class StateStore:
    """Thread-safe key/value scratchpad for inter-step state synchronization.

    Writes emit a ``state.snapshot`` event carrying the changed key so the
    run is fully auditable. Sub-agents read upstream outputs (e.g., the router
    decision, descriptive-stats payload) by name without direct coupling.
    """

    store: dict[str, Any] = field(default_factory=dict)
    _lock: threading.RLock = field(default_factory=threading.RLock, repr=False)
    bus: _EventBusLike | None = None
    source: str = "state-store"

    def set(self, key: str, value: Any) -> None:
        with self._lock:
            self.store[key] = value
        if self.bus is not None:
            self.bus.publish(
                "state.snapshot",
                self.source,
                {"key": key, "value_type": type(value).__name__},
            )

    def get(self, key: str, default: Any = None) -> Any:
        with self._lock:
            return self.store.get(key, default)

    def update(self, mapping: Mapping[str, Any]) -> None:
        for key, value in mapping.items():
            self.set(key, value)

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            return dict(self.store)

    def clear(self) -> None:
        with self._lock:
            self.store.clear()

    def __contains__(self, key: object) -> bool:
        with self._lock:
            return key in self.store


@dataclass
class LifecycleHooks:
    """Pre/post hooks around named skill/stage invocations.

    Pre-hooks receive ``(name, inputs)`` and may return ``("abort", reason)``
    to block a stage (used for quality gates and feature flags). Post-hooks
    receive ``(name, result, inputs)`` and are fire-and-forget (fault
    isolated). Both are optional; the harness works with an empty hook set.
    """

    pre_hooks: list[tuple[str, PreHook]] = field(default_factory=list)
    post_hooks: list[tuple[str, PostHook]] = field(default_factory=list)
    bus: _EventBusLike | None = None

    def register_pre(self, name_pattern: str, hook: PreHook) -> None:
        """Register a pre-hook; ``name_pattern`` matches skill names exactly."""
        self.pre_hooks.append((name_pattern, hook))

    def register_post(self, name_pattern: str, hook: PostHook) -> None:
        self.post_hooks.append((name_pattern, hook))

    def run(
        self,
        name: str,
        action: Callable[[Mapping[str, Any]], Any],
        inputs: Mapping[str, Any],
        correlation_id: str | None = None,
    ) -> Any:
        """Run ``action`` wrapped with matching pre/post hooks.

        Emits ``skill.invoke`` and ``skill.result`` (or ``phase.error``) events.
        If any matching pre-hook aborts, the action is skipped and the abort
        reason is raised as :class:`HookAbortError`.
        """
        for pattern, hook in self.pre_hooks:
            if pattern == "*" or pattern == name:
                outcome = hook(name, inputs)
                if outcome is not None:
                    reason = outcome[1]
                    if self.bus is not None:
                        self.bus.publish(
                            "gate.failed",
                            name,
                            {"reason": reason, "stage": "pre-hook"},
                            correlation_id=correlation_id,
                        )
                    raise HookAbortError(name, reason)

        if self.bus is not None:
            self.bus.publish("skill.invoke", name, {"inputs_keys": list(inputs)}, correlation_id)
        try:
            result = action(inputs)
        except Exception as exc:
            if self.bus is not None:
                self.bus.publish(
                    "phase.error",
                    name,
                    {"error": str(exc), "error_type": type(exc).__name__},
                    correlation_id,
                )
            raise
        if self.bus is not None:
            self.bus.publish(
                "skill.result",
                name,
                {"result_type": type(result).__name__},
                correlation_id,
            )

        for pattern, post_hook in self.post_hooks:
            if pattern == "*" or pattern == name:
                try:
                    post_hook(name, result, inputs)
                except Exception:  # noqa: BLE001 - fault isolation
                    logger.exception("Post-hook for %s failed", name)
        return result


class HookAbortError(RuntimeError):
    """Raised when a pre-hook aborts a stage."""

    def __init__(self, name: str, reason: str) -> None:
        self.name = name
        self.reason = reason
        super().__init__(f"Stage {name!r} aborted by hook: {reason}")


@dataclass
class HarnessContext:
    """Shared runtime context threaded through one harness run."""

    settings: Settings
    state: StateStore
    hooks: LifecycleHooks
    bus: _EventBusLike
    correlation_id: str | None = None

    @classmethod
    def create(
        cls,
        settings: Settings | None = None,
        bus: _EventBusLike | None = None,
    ) -> HarnessContext:
        settings = settings or get_settings()
        bus = bus or get_default_bus()
        state = StateStore(bus=bus)
        hooks = LifecycleHooks(bus=bus)
        return cls(settings=settings, state=state, hooks=hooks, bus=bus)

    def emit(self, kind: str, source: str, payload: Mapping[str, Any] | None = None) -> Event:
        return self.bus.publish(kind, source, payload, correlation_id=self.correlation_id)


def feature_flag_pre_hook(flag_name: str, flag_value: bool, message: str) -> PreHook:
    """Build a pre-hook that aborts a stage when a feature flag is off."""

    def _hook(name: str, inputs: Mapping[str, Any]) -> HookOutcome:
        if not flag_value:
            return ("abort", f"{flag_name} is disabled: {message}")
        return None

    return _hook


def quality_gate_pre_hook(
    check: Callable[[Mapping[str, Any]], tuple[bool, str]],
) -> PreHook:
    """Build a pre-hook from a predicate ``(inputs) -> (ok, reason)``."""

    def _hook(name: str, inputs: Mapping[str, Any]) -> HookOutcome:
        ok, reason = check(inputs)
        if not ok:
            return ("abort", reason)
        return None

    return _hook


def logging_post_hook(log: logging.Logger | None = None) -> PostHook:
    """Post-hook that logs the result type for observability."""
    log = log or logger

    def _hook(name: str, result: Any, inputs: Mapping[str, Any]) -> None:
        log.debug("stage %s produced %s", name, type(result).__name__)

    return _hook


__all__ = [
    "AbortSignal",
    "HookAbortError",
    "HookOutcome",
    "HarnessContext",
    "LifecycleHooks",
    "StateStore",
    "PostHook",
    "PreHook",
    "feature_flag_pre_hook",
    "logging_post_hook",
    "quality_gate_pre_hook",
]
