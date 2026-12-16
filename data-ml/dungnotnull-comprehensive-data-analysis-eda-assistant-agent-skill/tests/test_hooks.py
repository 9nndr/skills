"""Tests for lifecycle hooks, state store, and harness context."""

from __future__ import annotations

import pytest

from tools.event_bus import EventBus
from tools.hooks import (
    HarnessContext,
    HookAbortError,
    StateStore,
    feature_flag_pre_hook,
    logging_post_hook,
    quality_gate_pre_hook,
)


def test_state_store_set_and_get():
    store = StateStore()
    store.set("x", 1)
    assert store.get("x") == 1
    assert "x" in store
    assert store.snapshot() == {"x": 1}


def test_state_store_emits_event():
    events = []
    bus = EventBus()
    bus.subscribe(lambda e: events.append(e.kind))
    store = StateStore(bus=bus, source="store")
    store.set("plan", {"a": 1})
    assert "state.snapshot" in events


def test_lifecycle_hooks_run_action():
    hooks = __import__("tools.hooks", fromlist=["LifecycleHooks"]).LifecycleHooks()
    result = hooks.run("stage", lambda inputs: inputs["x"] * 2, {"x": 3})
    assert result == 6


def test_pre_hook_abort():
    hooks = __import__("tools.hooks", fromlist=["LifecycleHooks"]).LifecycleHooks()
    hooks.register_pre("stage", feature_flag_pre_hook("flag", False, "disabled"))
    with pytest.raises(HookAbortError):
        hooks.run("stage", lambda inputs: "done", {})


def test_pre_hook_passes_when_flag_on():
    hooks = __import__("tools.hooks", fromlist=["LifecycleHooks"]).LifecycleHooks()
    hooks.register_pre("stage", feature_flag_pre_hook("flag", True, "ok"))
    assert hooks.run("stage", lambda i: 5, {}) == 5


def test_quality_gate_pre_hook():
    hooks = __import__("tools.hooks", fromlist=["LifecycleHooks"]).LifecycleHooks()
    hooks.register_pre("gate", quality_gate_pre_hook(lambda i: (i.get("n", 0) >= 10, "too few")))
    with pytest.raises(HookAbortError):
        hooks.run("gate", lambda i: "ok", {"n": 1})
    assert hooks.run("gate", lambda i: "ok", {"n": 12}) == "ok"


def test_post_hook_failure_isolated(caplog):
    def bad(name, result, inputs):
        raise RuntimeError("post boom")

    hooks = __import__("tools.hooks", fromlist=["LifecycleHooks"]).LifecycleHooks()
    hooks.register_post("stage", bad)
    hooks.register_post("stage", logging_post_hook())
    assert hooks.run("stage", lambda i: 1, {}) == 1


def test_hooks_emit_skill_events():
    bus = EventBus()
    kinds = []
    bus.subscribe(lambda e: kinds.append(e.kind))
    hooks = __import__("tools.hooks", fromlist=["LifecycleHooks"]).LifecycleHooks(bus=bus)
    hooks.run("stage", lambda i: 1, {})
    assert "skill.invoke" in kinds
    assert "skill.result" in kinds


def test_hooks_emit_phase_error_on_action_failure():
    bus = EventBus()
    kinds = []
    bus.subscribe(lambda e: kinds.append(e.kind))
    hooks = __import__("tools.hooks", fromlist=["LifecycleHooks"]).LifecycleHooks(bus=bus)
    with pytest.raises(ValueError):
        hooks.run("stage", lambda i: (_ for _ in ()).throw(ValueError("x")), {})
    assert "phase.error" in kinds


def test_harness_context_create():
    ctx = HarnessContext.create()
    assert ctx.settings is not None
    assert ctx.bus is not None
    e = ctx.emit("harness.start", "test", {})
    assert e.kind == "harness.start"
