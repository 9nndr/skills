---
parent-skill: typed-properties
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/php/typed-properties/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Typed Properties

## Guard uninitialized reads with isset()

When a typed property may legitimately be uninitialized, test it with
`isset($this->prop)` before reading rather than comparing to `null`.

**Why:** `isset()` returns `false` for both unset and null typed properties, so it safely
gates a read that would otherwise throw an `Error`.

## Object-typed properties cannot have literal defaults

Do not attempt a literal default on an object-typed property; either make it
nullable with `= null` or assign the instance in the constructor.

**Why:** Property defaults must be constant expressions, so an object type has no valid
literal default and must be initialized in code.

## Use union types for genuinely multiple types

On PHP 8.0+, declare a union type (`int|string`) only when the property truly
accepts several concrete types; prefer a single type or a value object otherwise.

**Why:** Union types keep real polymorphic values type-checked, but an over-broad union
weakens the contract almost as much as `mixed`.
