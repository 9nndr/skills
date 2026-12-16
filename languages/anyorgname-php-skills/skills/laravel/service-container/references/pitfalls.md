---
parent-skill: service-container
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/service-container/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Laravel Service Container

## Resolving services inside register() causes ordering bugs

Calling `$this->app->make()` or resolving another service inside a provider's
`register()` can fail because that service's provider may not be registered yet.

**Why:** All providers' `register()` methods run before any `boot()`, so cross-service resolution in `register()` depends on load order.

**Fix:** Move resolution into `boot()`, which runs only after every provider has registered its bindings.

## Singletons holding request state leak across requests on workers

A `singleton()` that stores request-specific state keeps that state between
requests under a long-lived worker (Octane, queue worker).

**Why:** The single instance is reused across requests, so stale state bleeds into later requests.

**Fix:** Keep singletons stateless, or use `scoped()` bindings (Laravel 9+) so the
instance is rebuilt per request/job lifecycle.

## Resolving an unbound interface throws BindingResolutionException

Type-hinting an interface that has no binding makes the container throw
`BindingResolutionException` because it cannot instantiate an interface.

**Why:** The container has no way to know which concrete class satisfies the contract.

**Fix:** Bind the interface to a concrete in a service provider's `register()`, or
type-hint the concrete class directly if only one implementation exists.
