---
parent-skill: dependency-injection
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/spiral/dependency-injection/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Spiral Dependency Injection

## Capturing a scoped service inside a singleton

Injecting a request-scoped service into a singleton constructor captures the first request's instance forever.

**Why:** The singleton is built once and keeps a reference to a stale scoped instance, breaking every later request.

**Fix:** Resolve the scoped service on demand from the scope, or pass it as a method argument, not a constructor dependency of a singleton.

## Injecting a singleton that holds request state

A singleton that stores request-scoped data serves that data to later requests in the worker.

**Why:** The container reuses the singleton across requests, so the retained state leaks between users.

**Fix:** Keep singletons stateless, or resolve the stateful part from the request scope instead.

## Injecting an interface with no binding

Type-hinting an interface the container cannot resolve throws a container exception at resolution time.

**Why:** Without a binding the container has no concrete class to construct, and the error appears only when the service is first needed.

**Fix:** Bind the interface to an implementation in a bootloader before injecting it.
