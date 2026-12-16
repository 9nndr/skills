---
parent-skill: dependency-injection
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/spiral/dependency-injection/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Spiral Dependency Injection

## Use a factory closure for constructed dependencies

When a service needs config or computed arguments, bind it with a factory closure in
the bootloader rather than autowiring a partially-configured object.

**Why:** A factory closure resolves the exact construction the service needs, keeping
configuration in the binding instead of scattering it through consumers.

## Resolve request data through the request scope

Obtain request-scoped services (the current request, user context) through the
container scope for that request instead of injecting them into a singleton.

**Why:** Scopes give each request its own instance, so request data never bleeds across the
worker's requests the way a singleton dependency would.
