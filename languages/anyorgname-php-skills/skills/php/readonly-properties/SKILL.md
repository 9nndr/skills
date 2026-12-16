---
name: readonly-properties
description: >-
  Enforce write-once immutability with readonly properties (PHP 8.1) and readonly classes (PHP 8.2)
  — for value objects and DTOs, with clone-with awareness. Use when the user wants an object whose
  state cannot change after construction on PHP 8.1+, such as a value object or DTO; the user wants
  the engine to reject any write to a property after it is initialized, on PHP 8.1+; the user wants
  every property of a class to be immutable and reaches for a readonly class on PHP 8.2+. Keywords:
  readonly-properties, php81, immutability, value-object, readonly-class.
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
  php: '>=8.1'
  php-max: '8.4'
  tags:
    - readonly-properties
    - php81
    - immutability
    - value-object
    - readonly-class
    - entity
    - mutable
    - php80
    - legacy
    - setter
    - clone
    - defaults
  requires:
    - php/typed-properties
  related:
    - ai-rules/strategy-readonly-immutability
    - php/typed-properties
    - php/value-objects
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/php/readonly-properties/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Readonly Properties

## When to use

- The user wants an object whose state cannot change after construction on PHP 8.1+, such as a value object or DTO.
- The user wants the engine to reject any write to a property after it is initialized, on PHP 8.1+.
- The user wants every property of a class to be immutable and reaches for a readonly class on PHP 8.2+.

## When NOT to use

- Do not use readonly properties for entities whose state legitimately changes over their lifetime (e.g. an aggregate with status transitions).
- Do not use readonly properties when the target runtime is PHP 8.0 or earlier; enforce immutability with private properties and no setters instead.

## Core guidance

- **Initialize a readonly property exactly once, from inside the class** — Assign a readonly property exactly once, and only from within the declaring
class's scope (typically the constructor or promotion).
- **Readonly properties must be typed** — Always give a readonly property an explicit type
(`public readonly string $id`); an untyped readonly property is not allowed.

## Quick recipe

1. Declare the class and give it a promoted, typed readonly constructor, e.g.
`public function __construct(public readonly int $amount, public readonly string $currency)`. (verify: Constructing the object sets both properties and typing is enforced)
2. Add a `withAmount(int $amount): self` method that returns
`new self($amount, $this->currency)` instead of mutating the current object. (verify: Calling withAmount() returns a new object and leaves the original unchanged)
3. Assert that writing to a property from outside throws, e.g.
`$money->amount = 5;` raises `Error: Cannot modify readonly property`. (verify: The external write throws an Error rather than mutating the object)

## Best practices

- Declare immutable value objects with promoted readonly parameters:
`public function __construct(public readonly string $currency)`
- On PHP 8.2+, declare `readonly class Money` when all properties should be
immutable, instead of repeating `readonly` on each one
- To "change" a readonly value, add `withX()` methods that construct and return a
new instance rather than mutating the current one

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Storing mutable state behind a readonly property | The object appears immutable but its observable state still mutates, breaking the guarantee callers rely on. | Hold only immutable values (scalars, other readonly/value objects) inside readonly<br>properties, or defensively copy on the way in. |
| Marking mutable entities readonly | Readonly then forces awkward full-object reconstruction on every state change, fighting the entity's nature. | Reserve readonly for value objects and DTOs; keep mutable entities as ordinary<br>typed properties with controlled mutators. |
| Adding a setter to a readonly property | The write from the setter still throws `Cannot modify readonly property`, and the setter misrepresents the contract. | Remove the setter; expose a `withX()` method that returns a new instance for<br>derived state. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **clone cannot reassign a readonly property (pre-8.3)** — Before PHP 8.3, you cannot reassign a readonly property inside `__clone()`, so the
common "clone then tweak one field" pattern throws `Error: Cannot modify readonly property`. Fix: Build a new instance via the constructor (a `withX()` method) instead of clone-then-mutate;
on PHP 8.3+ use the `clone with` reinitialization support if available in your runtime.
2. **readonly properties cannot have a default value** — Declaring `public readonly int $x = 5;` is a fatal error — readonly properties may
not have a default at declaration. Fix: Drop the default and assign the value in the constructor (or a promoted parameter
default) instead.
3. **readonly is shallow — referenced objects stay mutable** — A readonly property protects only the reference; if it holds a mutable object or
array-backed object, that inner state can still change. Fix: Store immutable types inside readonly properties, or expose only copies, to get
deep immutability.

## Version notes

- **Readonly properties introduced in PHP 8.1** (PHP >=8.1) — The per-property `readonly` modifier arrived in PHP 8.1; it requires a typed property and allows a single in-scope write.
- **Readonly classes added in PHP 8.2** (PHP >=8.2) — PHP 8.2 added `readonly class`, which marks every declared property readonly and blocks dynamic properties.

## Security

- Not applicable — no I/O, auth, or untrusted input.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/php/readonly-properties.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Prerequisites:** [php/typed-properties](../../php/typed-properties/SKILL.md)  
**Related:** [ai-rules/strategy-readonly-immutability](../../ai-rules/strategy-readonly-immutability/SKILL.md), [php/typed-properties](../../php/typed-properties/SKILL.md), [php/value-objects](../../php/value-objects/SKILL.md)  

<!-- graph-fragment: graph/fragments/php/readonly-properties.yaml -->
