---
parent-skill: service-container
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/service-container/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Laravel Service Container

## Let the container auto-resolve concrete, type-hinted dependencies

For classes with only concrete, type-hinted constructor dependencies, add no
binding at all — the container resolves them automatically via reflection.

**Why:** Zero-config resolution keeps service providers small; explicit bindings are only
needed for interfaces, primitives, or custom construction logic.

## Use contextual binding when consumers need different implementations

When two classes need the same interface resolved to different concretes, use
`$app->when(A::class)->needs(Filesystem::class)->give(...)` rather than a global bind.

**Why:** Contextual binding scopes the implementation to one consumer, avoiding a global
binding that would force every caller onto the same concrete.

## Register bindings in a service provider's register method

Put container bindings in the `register()` method of a service provider; reserve
`boot()` for logic that depends on other services already being registered.

**Why:** `register()` runs before all providers boot, so binding there guarantees the
service is available; resolving services inside `register()` risks ordering bugs.
