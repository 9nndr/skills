---
parent-skill: eloquent-casting
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/eloquent-casting/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Eloquent Attribute Casting

## Use the Attribute accessor/mutator for one-off derived values

Use the modern `Attribute::make(get: ..., set: ...)` accessor/mutator for a
model-specific derived or formatted attribute that is not reused elsewhere.

**Why:** Accessors/mutators are the right tool for single-model logic; a cast class is
overkill when the transformation is not shared.

## Use CastsAttributes for reusable value-object conversion

Implement `CastsAttributes` with `get()` and `set()` when the same conversion
(a Money or Address value object) is reused across models.

**Why:** A cast class encapsulates both directions in one reusable unit, unlike an
accessor/mutator pair that lives on a single model.

## Choose collection over array for JSON columns you manipulate

Cast a JSON column to `collection` (or `AsCollection`) when you filter, map, or
reduce its contents, and to `array` when you only read or replace it wholesale.

**Why:** The collection cast returns a fluent Collection with map/filter/etc, while the
array cast returns a plain array better suited to whole-value replacement.

## Cast sensitive columns with encrypted casts

Cast at-rest-sensitive fields with `encrypted`, `encrypted:array`, or
`encrypted:collection` so Eloquent transparently encrypts on write and decrypts
on read.

**Why:** The encrypted cast keeps plaintext out of the database while the application
still works with the decrypted value.
