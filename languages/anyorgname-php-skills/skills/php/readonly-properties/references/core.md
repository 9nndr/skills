---
parent-skill: readonly-properties
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/php/readonly-properties/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Readonly Properties

## Combine readonly with constructor promotion

Declare immutable value objects with promoted readonly parameters:
`public function __construct(public readonly string $currency)`.

**Why:** Promotion plus readonly gives a one-line, typed, write-once property, which is the
idiomatic shape for value objects and DTOs.

## Prefer a readonly class when every property is immutable

On PHP 8.2+, declare `readonly class Money` when all properties should be
immutable, instead of repeating `readonly` on each one.

**Why:** A readonly class marks every declared property readonly and forbids dynamic
properties, making full immutability the default for that type.

## Return a new instance for derived state

To "change" a readonly value, add `withX()` methods that construct and return a
new instance rather than mutating the current one.

**Why:** Readonly forbids in-place writes, so a fresh instance is how immutable objects
express a modified copy.
