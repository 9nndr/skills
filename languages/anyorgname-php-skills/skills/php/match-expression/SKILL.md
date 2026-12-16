---
name: match-expression
description: >-
  Branch on a value with the PHP 8.0+ `match` expression — strict comparison, exhaustiveness,
  returning a value, and when to keep `switch`. Use when the user maps a single subject value to a
  result (status to label, code to message, enum case to behavior) on PHP 8.0+; the user needs to
  handle every case of an enum and wants a compile-time guarantee that no case is missed; the user
  wants to replace a `switch` that assigns or returns a value with a safer construct on PHP 8.0+.
  Keywords: match, php80, control-flow, exhaustiveness, type-safety.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '1'
  pack: php
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=8.0'
  php-max: '8.4'
  tags:
    - match
    - php80
    - control-flow
    - exhaustiveness
    - type-safety
    - php74
    - legacy
    - side-effects
    - enum
    - ternary
    - readability
    - switch
  related:
    - php/enums
    - php/error-handling
    - php/named-arguments
    - php/typed-properties
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/php/match-expression/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# PHP match Expression

## When to use

- The user maps a single subject value to a result (status to label, code to message, enum case to behavior) on PHP 8.0+.
- The user needs to handle every case of an enum and wants a compile-time guarantee that no case is missed.
- The user wants to replace a `switch` that assigns or returns a value with a safer construct on PHP 8.0+.

## When NOT to use

- Do not use match when the target runtime is PHP 7.4 or earlier; use a value-returning switch or an array map instead.
- Do not use this skill when each branch runs a block of side-effecting statements rather than producing a value.

## Core guidance

- **Treat match as an expression that yields a value** — Assign or return the whole `match` (`$label = match ($status) { ... };`) rather than
assigning the same variable inside every arm as you would in a `switch`.
- **Omit default to enforce exhaustiveness** — When matching over an enum or a closed set, omit the `default` arm so a missing
case throws `UnhandledMatchError` and static analysis flags it at build time.
- **Rely on match's strict comparison** — Reach for `match` when you want strict `===` comparison of the subject against
each arm, so `0`, `'0'`, and `false` never collapse into the same branch.

## Quick recipe

1. Confirm each `case` in the `switch` only computes one value and assigns it to the
same variable (or returns it); note that shared value across cases. (verify: Every case ends by assigning the same target or returning)
2. Turn each `case X:` into an arm `X =>`, group cases that share a result with commas,
and assign the whole `match` to the target variable. (verify: The `switch`, `break`, and repeated assignment are gone; one `match` remains)
3. Drop the `default` when the subject is a closed set you want to keep exhaustive;
keep an explicit `default` only when the input is genuinely open-ended. (verify: A new enum case triggers a static-analysis or UnhandledMatchError signal, not silent fallthrough)

## Best practices

- List several comma-separated values on a single arm (`1, 3, 5 => 'odd'`) when they
share a result, instead of duplicating the arm body
- Use `match (true)` with boolean conditions in each arm when branching on ranges
or predicates (`$score >= 90 => 'A'`) rather than a single equality subject

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Catch-all default over an enum | A default silently absorbs newly added enum cases, hiding the exact place that now needs updating. | Drop the default and let static analysis (PHPStan level 8) flag the non-exhaustive match at build time. |
| Nested ternaries where match fits | Nested ternaries are hard to read, error-prone with precedence, and were deprecated without parentheses. | Express the branching as a `match` where each condition and result is on its own arm. |
| Value-returning switch on PHP 8+ | Such a switch relies on loose comparison, needs manual `break`s, and repeats the<br>assignment target — all bugs and boilerplate that match removes. | Replace it with a single `match` expression assigned or returned directly. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **Arms cannot hold multiple statements** — Each match arm must be a single expression; you cannot put a statement block or multiple lines after `=>`. Fix: Return a value from each arm and act on it after the match, or extract the per-branch
work into a method call; if branches are genuinely imperative, use if/elseif instead.
2. **Strict comparison misses loosely-typed subjects** — Because match uses `===`, an integer subject like `1` never matches a string arm
`'1'`, so a numeric string from `$_GET` silently falls through to no arm. Fix: Normalize the subject to the expected type before matching (e.g. `(int) $input`), or
make the arms match the actual runtime type of the subject.
3. **No matching arm throws UnhandledMatchError** — A `match` with no `default` throws `\UnhandledMatchError` when the subject matches no arm. Fix: For closed sets (enums) rely on this fail-fast behavior plus static analysis; for
open input add an explicit `default` that returns a safe fallback or throws a domain error.

## Version notes

- **match introduced in PHP 8.0** (PHP >=8.0) — The `match` expression, with strict comparison and UnhandledMatchError, is available from PHP 8.0.

## Security

- Not applicable — no I/O, auth, or untrusted input.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/php/match-expression.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [php/enums](../../php/enums/SKILL.md), [php/error-handling](../../php/error-handling/SKILL.md), [php/named-arguments](../../php/named-arguments/SKILL.md), [php/typed-properties](../../php/typed-properties/SKILL.md)  

<!-- graph-fragment: graph/fragments/php/match-expression.yaml -->
