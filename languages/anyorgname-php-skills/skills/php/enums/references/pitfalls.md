---
parent-skill: enums
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/php/enums/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: PHP Enums

## from() throws ValueError on unknown input

Calling `Enum::from($userInput)` on an unknown value throws an uncaught `ValueError`.

**Why:** Unhandled, the ValueError becomes an HTTP 500 and leaks a stack trace.

**Fix:** Use `tryFrom()` and handle `null`, or wrap `from()` in a try/catch at trust boundaries.

## Adding a case breaks non-exhaustive match

A `match ($enum)` without a `default` throws `UnhandledMatchError` when a new case is added.

**Why:** This is usually desirable (fail fast) but surprises teams that expected a silent fallthrough.

**Fix:** Rely on static analysis (PHPStan level 8) to flag non-exhaustive matches at build time rather than adding a catch-all default that hides new cases.

## Pure enums do not serialize to a scalar

A pure (non-backed) enum has no `->value`, so `json_encode()` emits an object, not a scalar.

**Why:** APIs and storage expecting a string or int silently receive an empty object or break.

**Fix:** Use a backed enum when the value crosses a serialization boundary (JSON, DB, cache).
