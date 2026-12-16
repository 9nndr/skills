---
parent-skill: attributes
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/php/attributes/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: PHP Attributes

## Cache attribute scans instead of reflecting per request

Scan attributes once at build or boot time and cache the resolved map (routes,
constraints) rather than reflecting classes on every request.

**Why:** Reflection walks class metadata on each call; caching the compiled result keeps
attribute-driven frameworks fast in production.

## Keep attribute arguments constant expressions

Pass only compile-time constant expressions as attribute arguments — literals,
constants, `::class`, and enum cases (PHP 8.1+). Move dynamic values into the
constructor logic of the consumer instead.

**Why:** Attribute arguments are evaluated as constant expressions; a function call or
variable there is a fatal error, not a runtime lookup.

## Read attributes via Reflection and newInstance()

Read attributes with `$ref->getAttributes(Route::class)` and call
`->newInstance()` on each result to get a typed attribute object, rather than
inspecting raw argument arrays.

**Why:** `newInstance()` runs the attribute constructor, applying defaults and type
coercion, so consumers get a validated object instead of loose scalars.

## Use promoted typed constructor properties for attribute data

Give the attribute class a promoted, typed constructor
(`public function __construct(public string $path)`) so its arguments are stored
as readonly-friendly typed properties.

**Why:** Typed promoted properties document the attribute's shape, validate arguments on
construction, and give consumers autocomplete on the resolved instance.
