---
parent-skill: phpunit-basics
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/testing/phpunit-basics/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: PHPUnit Testing Basics

## assertEquals ignores type differences

`assertEquals('1', 1)` passes because it compares loosely, so a method that
regresses from `int` to numeric-string slips through the test.

**Why:** The loose comparison hides exactly the type bugs strict typing was meant to prevent.

**Fix:** Use `assertSame()` for scalars and identity; keep `assertEquals()` only for genuine structural equality.

## Non-static data providers are deprecated

A data provider declared as a non-static method emits a deprecation in PHPUnit 10 and
errors in PHPUnit 11.

**Why:** PHPUnit now calls providers before instantiating the test class, so an instance method cannot be invoked.

**Fix:** Declare every data provider `public static function` and reference it with the `#[DataProvider]` attribute.

## Static or property state leaks between tests

State stored in static properties, or built once in the constructor, persists across
tests in the same class and makes results depend on execution order.

**Why:** An order-dependent suite passes locally and fails in CI (or in isolation), which is hard to diagnose.

**Fix:** Rebuild all fixtures in `setUp()`, avoid static mutable state, and reset any shared
singletons in `tearDown()`.
