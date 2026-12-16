---
parent-skill: value-objects
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/php/value-objects/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Value Objects

## Storing money as a float

Backing a Money value object with a float leads to rounding errors in arithmetic and comparison.

**Why:** Binary floats cannot represent most decimal amounts exactly, so totals drift by fractions of a cent.

**Fix:** Store money as integer minor units (cents) plus a currency, and do arithmetic on the integer.

## Using === to compare value objects

Comparing two value objects with `===` tests object identity, so equal contents can compare as not equal.

**Why:** Distinct instances built from the same data are different objects; `===` returns false
even though the values are logically equal.

**Fix:** Add and use an `equals(self $other): bool` method (or `==` on identical shapes) to compare by value.

## Mutating a readonly property when cloning

Assigning to a `readonly` property outside its declaring scope — including inside
`__clone()` on PHP 8.1/8.2 — throws an `Error`.

**Why:** Readonly properties are write-once in their declaring class; naive clone-and-edit code
fatals instead of producing a changed copy.

**Fix:** Build changed copies with `with*()` methods that construct a fresh instance; on PHP 8.3+,
reinitialize readonly properties inside `__clone()` if you need clone-based copies.
