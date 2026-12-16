---
name: named-arguments
description: >-
  Pass arguments by parameter name in PHP 8.0+ — skip optional parameters, make boolean flags
  readable, and keep call sites stable as signatures grow. Use when the user wants a call with bare
  `true`/`false` or unlabeled literals to read clearly on PHP 8.0+; the user calls a constructor or
  function that takes many same-typed parameters and wants call sites to stay self-documenting on
  PHP 8.0+; the user calls a function with several optional parameters but only wants to set a later
  one on PHP 8.0+. Keywords: named-arguments, php80, readability, api-design.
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
    - named-arguments
    - php80
    - readability
    - api-design
    - php74
    - legacy
    - flags
    - optionals
    - backward-compat
    - ordering
    - syntax
    - variadics
  related:
    - php/match-expression
    - php/readonly-properties
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/php/named-arguments/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# PHP Named Arguments

## When to use

- The user wants a call with bare `true`/`false` or unlabeled literals to read clearly on PHP 8.0+.
- The user calls a constructor or function that takes many same-typed parameters and wants call sites to stay self-documenting on PHP 8.0+.
- The user calls a function with several optional parameters but only wants to set a later one on PHP 8.0+.

## When NOT to use

- Do not use named arguments when the target runtime is PHP 7.4 or earlier; use positional arguments or an options array instead.
- Do not use this skill when a call has a single, self-evident argument where a name adds noise, not clarity.

## Core guidance

- **Name boolean and literal flag arguments** — Label boolean or bare-literal flags at the call site (`json_encode($v, flags: JSON_PRETTY_PRINT)`,
`->save(force: true)`) so the reader sees intent without opening the signature.
- **Skip to a late optional parameter by name** — When you need only one late optional parameter, pass it by name
(`array_slice($a, offset: 2, preserve_keys: true)`) instead of repeating every
default in between.

## Quick recipe

1. Find the call's bare booleans, nulls, and same-typed literals that a reader cannot
interpret without opening the function signature. (verify: You can point to at least one argument whose meaning is not obvious from the value)
2. Prefix each unclear argument with its parameter name from the signature, keeping any
leading positional arguments in place before the named ones. (verify: Every flag and same-typed literal now reads as `name: value`)
3. Remove any default-valued arguments you only passed to reach a later one, then run the
test suite to confirm the defaults still produce the same behavior. (verify: The call is shorter, self-documenting, and the tests still pass)

## Best practices

- Once every argument is named, pass them in any order that reads best; the runtime
binds by name, not position
- When constructing value objects with promoted constructor parameters, call `new`
with named arguments (`new Money(amount: 500, currency: 'USD')`) rather than
positionally
- Mix styles by listing all positional arguments first, then the named ones
(`f($a, $b, verbose: true)`); never place a positional argument after a named one

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Bare boolean flags at the call site | The reader cannot tell what each flag means, and any transposition is a silent behavior change. | Name each flag (`->export($data, pretty: true, includeHeaders: false, gzip: true)`). |
| Padding a call with nulls to reach an optional | The null padding is noise, hides which argument you actually care about, and can override a non-null default. | Pass only the parameter you want, by name, and let the rest keep their defaults. |
| Untyped options array where named args fit | An options array loses type checking, IDE completion, and static analysis; typos in<br>keys fail silently instead of at the call. | Declare real typed parameters with defaults and let callers use named arguments. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **Renaming a parameter breaks named callers** — Once callers use named arguments, the parameter name becomes part of the public API;
renaming it breaks every named call site. Fix: Treat parameter names of public/library APIs as stable, and when you must rename,
ship it as a documented breaking change with a deprecation window.
2. **A positional argument after a named one is fatal** — Placing a positional argument after a named argument (`f(name: $a, $b)`) is a fatal
`cannot use positional argument after named argument` error. Fix: List all positional arguments first, then the named ones; or name every argument.
3. **Named args into variadics become string keys** — Passing named arguments into a variadic parameter (`...$args`) collects them as
string-keyed entries in `$args`, not positional ones. Fix: Read variadic values by their string key, or avoid mixing named arguments with a
numerically-indexed variadic.

## Version notes

- **Named arguments introduced in PHP 8.0** (PHP >=8.0) — Named arguments, including skipping optionals and spreading string-keyed arrays with
`...`, are available from PHP 8.0.

## Security

- Not applicable — no I/O, auth, or untrusted input.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/php/named-arguments.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [php/match-expression](../../php/match-expression/SKILL.md), [php/readonly-properties](../../php/readonly-properties/SKILL.md)  

<!-- graph-fragment: graph/fragments/php/named-arguments.yaml -->
