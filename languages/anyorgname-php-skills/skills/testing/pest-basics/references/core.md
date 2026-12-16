---
parent-skill: pest-basics
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/testing/pest-basics/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Pest PHP Testing Basics

## Share setup with beforeEach instead of repeating it

Put per-test setup in a `beforeEach(function () { ... })` hook and expose state
via `$this`, rather than repeating arrangement code in every test closure.

**Why:** `beforeEach()` runs before each test in the file, so shared fixtures live in one
place and stay consistent across cases.

## Tag tests into groups for selective runs

Tag slow or category-specific tests with `->group('slow')` so CI can include or
exclude them via `pest --group=slow` or `pest --exclude-group=slow`.

**Why:** Groups let a suite be sliced without editing test files, keeping fast feedback
loops separate from heavier runs.

## Use higher-order tests for one-liner expectations

When a test only asserts on a single subject, chain expectations directly off
`test(...)` (a higher-order test) instead of writing a closure body.

**Why:** Higher-order tests proxy method and expectation calls onto the test, turning a
trivial closure into a readable one-liner.
