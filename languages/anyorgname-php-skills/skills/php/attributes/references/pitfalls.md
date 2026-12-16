---
parent-skill: attributes
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/php/attributes/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: PHP Attributes

## getAttributes() returns reflectors, not instances

`getAttributes()` returns `ReflectionAttribute` objects, not your attribute
instances; reading `->getName()` or `->getArguments()` skips constructor logic.

**Why:** Consumers that forget `->newInstance()` never apply defaults or type coercion and
operate on raw argument arrays instead of a validated object.

**Fix:** Call `->newInstance()` on each `ReflectionAttribute` to get the real,
constructor-validated attribute object before using it.

## Attributes are not inherited by getAttributes()

`ReflectionClass::getAttributes()` reads only attributes declared on that class,
not attributes on parent classes or implemented interfaces.

**Why:** Teams assume attribute inheritance like annotations in some frameworks and are
surprised when a base-class attribute is invisible on the child.

**Fix:** Walk the class hierarchy explicitly (`getParentClass()`, `getInterfaces()`) and
merge their attributes if inherited metadata is required.

## newInstance() errors when the class lacks

Calling `newInstance()` on a class that is not itself annotated with
`#[Attribute]` throws `Error: Attempting to use non-attribute class ... as attribute`.

**Why:** Any class can be written between `#[ ]`, but only ones marked `#[Attribute]` may be
instantiated by Reflection, so the failure appears only at read time.

**Fix:** Add `#[Attribute]` (with target flags) to every class you intend to use as an
attribute.
