"""Tests for the event bus."""

from __future__ import annotations

from datetime import datetime

from tools.event_bus import Event, EventBus, NullEventBus, logging_subscriber


def test_publish_returns_event_with_sequence():
    bus = EventBus(clock=lambda: datetime(2026, 1, 1))
    e = bus.publish("phase.start", "x", {"k": 1})
    assert isinstance(e, Event)
    assert e.sequence == 1
    assert e.kind == "phase.start"
    assert e.payload == {"k": 1}
    e2 = bus.publish("phase.end", "x")
    assert e2.sequence == 2


def test_subscribers_dispatched():
    received = []
    bus = EventBus()
    bus.subscribe(lambda e: received.append(e.kind))
    bus.publish("harness.start", "h")
    bus.publish("phase.start", "p")
    assert received == ["harness.start", "phase.start"]


def test_unsubscribe():
    received = []
    bus = EventBus()
    unsub = bus.subscribe(lambda e: received.append(e.kind))
    bus.publish("a", "x")
    unsub()
    bus.publish("b", "x")
    assert received == ["a"]


def test_subscriber_failure_isolated(caplog):
    def bad(_):
        raise RuntimeError("boom")

    bus = EventBus()
    bus.subscribe(bad)
    bus.subscribe(lambda e: None)
    bus.publish("phase.start", "x")
    assert bus.history()[-1].kind == "phase.start"


def test_history_by_kind():
    bus = EventBus()
    bus.publish("gate.check", "g")
    bus.publish("phase.start", "p")
    bus.publish("gate.check", "g")
    assert len(bus.history_by_kind("gate.check")) == 2


def test_null_bus():
    nb = NullEventBus()
    assert nb.publish("x", "y").kind == "x"
    assert nb.history() == []
    nb.subscribe(lambda e: None)()  # unsubscribe noop


def test_logging_subscriber_does_not_raise(caplog):
    import logging

    caplog.set_level(logging.INFO)

    bus = EventBus()
    bus.subscribe(logging_subscriber(logging.getLogger("test")))
    bus.publish("harness.start", "h", {"a": 1})
    assert "event" in caplog.text
