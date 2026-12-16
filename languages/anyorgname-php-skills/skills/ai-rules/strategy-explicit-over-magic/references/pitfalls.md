---
parent-skill: strategy-explicit-over-magic
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-explicit-over-magic/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Strategy — Explicit Over Magic

## Global state makes behavior order-dependent

Reading and writing global or static state makes a function's result depend on
what ran before it, not just its arguments.

**Why:** The hidden coupling makes behavior order-dependent and tests flaky, since the
global carries state between unrelated calls.

**Fix:** Pass the needed state in as parameters or injected dependencies so each call is
self-contained and reproducible.

## __call hides the real API from tooling

Routing calls through __call means the class's real methods are invisible to
autocomplete, refactoring tools, and static analysis.

**Why:** Readers cannot see what the object supports, and tools cannot verify calls, so
errors surface only at runtime.

**Fix:** Declare each supported method explicitly; if a large surface must be generated,
emit real method stubs rather than dispatching through __call.

## A typo silently creates a new dynamic property

With dynamic properties, a misspelled assignment quietly creates a new property
instead of raising an error.

**Why:** The intended field keeps its old value while the typo'd one holds the new data,
producing a bug that no tool flags at write time.

**Fix:** Declare properties explicitly so a misspelled name is a clear error, and enable
strict property handling where the runtime supports it.
