---
parent-skill: pest-basics
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/testing/pest-basics/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Pest PHP Testing Basics

## Dataset arguments must be consumed by the closure

A `->with([...])` dataset passes each row as closure arguments; forgetting to
declare those parameters silently ignores the data and runs the same assertion.

**Why:** Pest cannot inject values the closure does not accept, so every row exercises the
default state and the parametrization is a no-op.

**Fix:** Declare one closure parameter per dataset column and assert against it.

## Arrow functions break $this binding in tests

Using an arrow function (`fn () => ...`) for a `test()` body loses Pest's `$this`
binding, so `beforeEach()` state is unreachable.

**Why:** Pest binds each test closure to its own `TestCase`; arrow functions capture the
outer scope instead, so `$this->fixture` is undefined.

**Fix:** Use a full `function () { ... }` closure for any test that reads `$this`.

## toBe compares identity, not equality

`expect($a)->toBe($b)` uses strict `===`, so comparing two equal-but-distinct
arrays or objects fails even though their contents match.

**Why:** `toBe()` is identity/strict comparison; `toEqual()` is loose value comparison, and
confusing them produces false failures on structurally-equal data.

**Fix:** Use `toEqual()` for structural equality and reserve `toBe()` for scalars and same-instance checks.
