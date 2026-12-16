---
parent-skill: typed-properties
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/php/typed-properties/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Typed Properties

## Typed property must not be accessed before initialization

Reading a non-nullable typed property that was never assigned throws
`Error: Typed property Foo::$bar must not be accessed before initialization`.

**Why:** A typed property without a default has no implicit `null`; the engine treats an
unassigned read as a fatal error rather than returning `null`.

**Fix:** Initialize the property in the constructor, give it a default, or make it nullable
(`?T = null`) if absence is valid.

## Null-coalescing an uninitialized typed property hides bugs

`$this->prop ?? $default` silently returns the default for an uninitialized typed
property, masking a missing initialization instead of surfacing it.

**Why:** `??` suppresses the uninitialized `Error`, so a genuinely-forgotten assignment
looks like a legitimate absent value.

**Fix:** Reserve `??`/`isset()` for properties that are intentionally optional; initialize
required properties so the `Error` still fires on real bugs.

## unset() puts a typed property back into the uninitialized state

Calling `unset($this->prop)` on a typed property does not set it to `null`; it
returns it to the uninitialized state, so later reads throw again.

**Why:** Developers expect `unset()` to clear to `null`, but a typed property has no null
fallback unless it is nullable.

**Fix:** Assign `null` to a nullable property to "clear" it; use `unset()` only when you
intend a subsequent read to be an error.
