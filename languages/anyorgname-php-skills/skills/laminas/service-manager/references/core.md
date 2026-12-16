---
parent-skill: service-manager
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/laminas/service-manager/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Laminas Service Manager

## Reserve abstract factories for open service families

Register an abstract factory only when a set of services shares one construction
path and the exact names are not known ahead of time; implement `canCreate()`
narrowly so it does not shadow explicitly registered services.

**Why:** Abstract factories are consulted for any unresolved name, so a broad `canCreate()`
can intercept unrelated requests and hide missing-service errors.

## Decorate with a delegator factory, not by rewriting the factory

To add cross-cutting behavior (logging, caching, events) to an existing service,
attach a delegator factory under `delegators` that wraps the produced instance,
leaving the original factory untouched.

**Why:** Delegators compose non-invasively, so the base service stays reusable and multiple
concerns can be layered by listing several delegators in order.

## Mark stateful services non-shared to get fresh instances

Leave services shared (the default, one instance per container) unless a service
holds request-specific mutable state; set `shared` to false for those so each
`get()` returns a fresh instance.

**Why:** Sharing a stateful service leaks state between callers within a request, which
causes hard-to-trace bugs; non-shared restores isolation at the cost of re-construction.
