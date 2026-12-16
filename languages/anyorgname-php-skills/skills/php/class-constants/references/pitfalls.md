---
parent-skill: class-constants
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/php/class-constants/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Class Constants

## Treating an array constant as immutable data

An array class constant cannot be mutated in place, but code that copies it and edits
the copy assumes changes stick — they do not affect the constant.

**Why:** The constant is a fixed value; a modified copy is a separate array, which surprises
callers expecting a shared mutable structure.

**Fix:** Keep constants for truly fixed data; when callers need to build on it, expose a method
that returns a fresh, explicitly-modified array.

## A self reference ignores a subclass override

A method using `self::CONST` keeps the parent value even when a subclass redefines the constant.

**Why:** `self::` resolves to the defining class, so the override is silently ignored and the
subclass behaves like the parent.

**Fix:** Use `static::CONST` when a subclass is meant to override the value (late static binding).

## Constant visibility modifiers need PHP 7.1+

Writing `private const` or `protected const` on PHP 7.0 or earlier is a fatal parse error.

**Why:** Visibility modifiers on class constants were only added in PHP 7.1.

**Fix:** On PHP 7.0, drop the modifier (constants are public) or upgrade the runtime.
