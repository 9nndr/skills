---
parent-skill: readonly-properties
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/php/readonly-properties/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Readonly Properties

## clone cannot reassign a readonly property (pre-8.3)

Before PHP 8.3, you cannot reassign a readonly property inside `__clone()`, so the
common "clone then tweak one field" pattern throws `Error: Cannot modify readonly property`.

**Why:** A cloned object's readonly properties are already initialized, and reassigning them
in `__clone` counts as a second write.

**Fix:** Build a new instance via the constructor (a `withX()` method) instead of clone-then-mutate;
on PHP 8.3+ use the `clone with` reinitialization support if available in your runtime.

## readonly properties cannot have a default value

Declaring `public readonly int $x = 5;` is a fatal error — readonly properties may
not have a default at declaration.

**Why:** A default would be a write outside the constructor, which contradicts the
initialize-once-in-scope rule the engine enforces.

**Fix:** Drop the default and assign the value in the constructor (or a promoted parameter
default) instead.

## readonly is shallow — referenced objects stay mutable

A readonly property protects only the reference; if it holds a mutable object or
array-backed object, that inner state can still change.

**Why:** Readonly forbids reassigning the property, not mutating what it points to, so
`$obj->list->add(...)` still works on a readonly `$list`.

**Fix:** Store immutable types inside readonly properties, or expose only copies, to get
deep immutability.
