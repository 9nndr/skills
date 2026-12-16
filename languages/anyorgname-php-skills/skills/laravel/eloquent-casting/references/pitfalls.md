---
parent-skill: eloquent-casting
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/eloquent-casting/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Eloquent Attribute Casting

## Mutating an array cast in place does not persist

With an `array` cast, `$model->options['key'] = 'x'` does not mark the attribute
dirty, so the change is silently lost on save.

**Why:** The cast returns a copy of the array; mutating the copy never flows back into the
model's attribute state.

**Fix:** Reassign the whole attribute — `$model->options = [...$model->options, 'key' => 'x']` —
or use the `AsArrayObject` cast which tracks nested mutations.

## datetime cast serializes with the wrong format

A bare `datetime` cast serializes to Laravel's default format; teams expecting a
specific wire format get surprising JSON output.

**Why:** The cast controls both the Carbon instance and its serialized representation, so
format assumptions elsewhere break.

**Fix:** Pin the format with `datetime:Y-m-d H:i:s` (or `immutable_datetime`) on the cast
so read, write, and serialization all agree.

## decimal cast returns a string, not a float

The `decimal:2` cast returns a fixed-precision string, so strict `===` float
comparisons and arithmetic assumptions fail.

**Why:** Decimals are cast to strings to preserve precision; treating them as floats
reintroduces rounding error the cast was meant to avoid.

**Fix:** Do money math with a decimal library or integer minor units, and compare the
cast value as a string rather than a float.

## Enum cast throws on a stored value outside the enum

An enum cast calls `Enum::from()` on the stored scalar, so a legacy or corrupt
row with an unknown value throws a `ValueError` when the model hydrates.

**Why:** Existing rows written before the enum existed may hold values no case maps to,
and `from()` rejects them at read time.

**Fix:** Backfill or migrate legacy rows to valid enum values before switching on the
enum cast, and add cases for every value already stored.
