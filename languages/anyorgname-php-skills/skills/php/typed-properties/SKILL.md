---
name: typed-properties
description: >-
  Declare explicit types on class properties (PHP 7.4+) — nullable, union types (8.0), and safe
  handling of the uninitialized state — for stronger contracts. Use when the user adds explicit
  types to class properties for stronger contracts on PHP 7.4+; the user wants a property that may
  legitimately hold `null`, distinct from an unset property, on PHP 7.4+; the user declares typed
  properties through constructor property promotion on PHP 8.0+. Keywords: typed-properties, php74,
  type-safety, uninitialized, union-types.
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
  php: '>=7.4'
  tags:
    - typed-properties
    - php74
    - type-safety
    - uninitialized
    - union-types
    - mixed
    - php73
    - legacy
    - docblock
    - nullable
    - initialization
    - error-handling
  related:
    - ai-rules/strategy-explicit-over-magic
    - codeigniter/controllers
    - drupal/module-development
    - laravel/service-container
    - php/migrate-php74-to-php80
    - php/readonly-properties
    - slim/routing
    - spiral/dependency-injection
    - spiral/framework-structure
    - yii2/structure-basics
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/php/typed-properties/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Typed Properties

## When to use

- The user adds explicit types to class properties for stronger contracts on PHP 7.4+.
- The user wants a property that may legitimately hold `null`, distinct from an unset property, on PHP 7.4+.
- The user declares typed properties through constructor property promotion on PHP 8.0+.

## When NOT to use

- Do not force a narrow type when the property genuinely holds heterogeneous or dynamic data; model it as an object or a typed collection instead.
- Do not use typed properties when the target runtime is PHP 7.3 or earlier; document types in docblocks instead.

## Core guidance

- **Initialize non-nullable typed properties in the constructor** — Assign every non-nullable typed property a value in the constructor (or via a
promoted parameter) so the object is never left in the uninitialized state.
- **Distinguish nullable from uninitialized** — Use `?T` with a `= null` default when "absent" is a valid state you want to read
as `null`; leave a property uninitialized only when reading it before assignment
should be a hard error.

## Quick recipe

1. Add the native type to the property declaration, e.g.
`private string $name;` or `private ?DateTimeImmutable $deletedAt;`. (verify: Assigning a wrong-typed value now raises a `TypeError`)
2. Assign every non-nullable typed property in the constructor, or promote it with
`public function __construct(private string $name)`. (verify: A freshly-constructed object can read the property without an `Error`)
3. For any property that may stay uninitialized, gate reads with
`isset($this->prop)` and return a safe fallback. (verify: Reading before assignment returns the fallback, never a fatal `Error`)

## Best practices

- When a typed property may legitimately be uninitialized, test it with
`isset($this->prop)` before reading rather than comparing to `null`
- Do not attempt a literal default on an object-typed property; either make it
nullable with `= null` or assign the instance in the constructor
- On PHP 8.0+, declare a union type (`int|string`) only when the property truly
accepts several concrete types; prefer a single type or a value object otherwise

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Relying on docblock types on PHP 7.4+ | Docblock types are not enforced by the engine, so wrong assignments pass silently at runtime. | Add the native property type; keep `@var` only for shapes the type system cannot<br>express (e.g. `list<User>`). |
| Typing everything as mixed to silence the engine | A `mixed` property accepts anything, so it gives none of the safety that typing properties is meant to provide. | Declare the actual type; if absence is valid make it nullable, and initialize it<br>in the constructor. |
| Making a property nullable only to dodge initialization | A spurious nullable pushes null-checks onto every caller and hides the real<br>contract that the value is always present. | Keep the property non-nullable and initialize it in the constructor; reserve `?`<br>for genuinely optional values. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **Typed property must not be accessed before initialization** — Reading a non-nullable typed property that was never assigned throws
`Error: Typed property Foo::$bar must not be accessed before initialization`. Fix: Initialize the property in the constructor, give it a default, or make it nullable
(`?T = null`) if absence is valid.
2. **Null-coalescing an uninitialized typed property hides bugs** — `$this->prop ?? $default` silently returns the default for an uninitialized typed
property, masking a missing initialization instead of surfacing it. Fix: Reserve `??`/`isset()` for properties that are intentionally optional; initialize
required properties so the `Error` still fires on real bugs.
3. **unset() puts a typed property back into the uninitialized state** — Calling `unset($this->prop)` on a typed property does not set it to `null`; it
returns it to the uninitialized state, so later reads throw again. Fix: Assign `null` to a nullable property to "clear" it; use `unset()` only when you
intend a subsequent read to be an error.

## Version notes

- **Typed properties introduced in PHP 7.4** (PHP >=7.4) — Native property type declarations and the uninitialized state arrived in PHP 7.4.
- **Union types and property promotion in PHP 8.0** (PHP >=8.0) — PHP 8.0 added union types (`int|string`) and constructor property promotion, both of which apply to typed properties.

## Security

- Not applicable — no I/O, auth, or untrusted input.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/php/typed-properties.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [ai-rules/strategy-explicit-over-magic](../../ai-rules/strategy-explicit-over-magic/SKILL.md), [codeigniter/controllers](../../codeigniter/controllers/SKILL.md), [drupal/module-development](../../drupal/module-development/SKILL.md), [laravel/service-container](../../laravel/service-container/SKILL.md), [php/migrate-php74-to-php80](../../php/migrate-php74-to-php80/SKILL.md), [php/readonly-properties](../../php/readonly-properties/SKILL.md), [slim/routing](../../slim/routing/SKILL.md), [spiral/dependency-injection](../../spiral/dependency-injection/SKILL.md), [spiral/framework-structure](../../spiral/framework-structure/SKILL.md), [yii2/structure-basics](../../yii2/structure-basics/SKILL.md)  

<!-- graph-fragment: graph/fragments/php/typed-properties.yaml -->
