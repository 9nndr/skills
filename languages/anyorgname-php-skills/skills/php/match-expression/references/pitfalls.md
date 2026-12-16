---
parent-skill: match-expression
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/php/match-expression/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: PHP match Expression

## Arms cannot hold multiple statements

Each match arm must be a single expression; you cannot put a statement block or multiple lines after `=>`.

**Why:** Trying to run several statements per branch does not parse, and cramming them into one expression hurts readability.

**Fix:** Return a value from each arm and act on it after the match, or extract the per-branch
work into a method call; if branches are genuinely imperative, use if/elseif instead.

## Strict comparison misses loosely-typed subjects

Because match uses `===`, an integer subject like `1` never matches a string arm
`'1'`, so a numeric string from `$_GET` silently falls through to no arm.

**Why:** Developers migrating from loose `switch` expect `'1'` and `1` to match and hit an UnhandledMatchError.

**Fix:** Normalize the subject to the expected type before matching (e.g. `(int) $input`), or
make the arms match the actual runtime type of the subject.

## No matching arm throws UnhandledMatchError

A `match` with no `default` throws `\UnhandledMatchError` when the subject matches no arm.

**Why:** On untrusted or open-ended input this uncaught error becomes an HTTP 500 and leaks a stack trace.

**Fix:** For closed sets (enums) rely on this fail-fast behavior plus static analysis; for
open input add an explicit `default` that returns a safe fallback or throws a domain error.
