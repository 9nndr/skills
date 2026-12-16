---
parent-skill: enums
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/php/enums/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: PHP Enums

## Enumerate values with cases() instead of hardcoding

Use the generated `Enum::cases()` method to iterate all values (for dropdowns,
validation lists, or seeding) instead of maintaining a separate array.

**Why:** `cases()` is always in sync with the declared cases, so lists never drift from
the source of truth.

## Implement interfaces to share enum contracts

Have enums implement an interface when several enums must be used
interchangeably (e.g. a `HasLabel` contract) or injected behind an abstraction.

**Why:** Enums can implement interfaces and declare constants, which lets callers depend
on a contract rather than a concrete enum type.

## Attach behavior with methods instead of external maps

Put value-specific behavior (labels, colors, transitions) in methods on the enum
itself, typically with a `match ($this)` expression, rather than in external arrays.

**Why:** Methods keep behavior next to the cases, stay exhaustive under static analysis,
and avoid drift between the value list and lookup tables.
