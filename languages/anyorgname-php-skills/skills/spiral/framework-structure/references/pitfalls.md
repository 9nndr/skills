---
parent-skill: framework-structure
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/spiral/framework-structure/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Spiral Framework Structure

## Mutable state on a singleton leaks across requests

A singleton that stores request data keeps it for the next request in the same worker.

**Why:** RoadRunner reuses the worker, so mutable singleton state bleeds between users and requests.

**Fix:** Keep singletons stateless; resolve request-scoped data from the container scope each request.

## Static caches never expire in a worker

A static property used as a cache is not reset between requests under RoadRunner.

**Why:** The static grows unbounded across the worker's lifetime, causing memory growth and stale reads.

**Fix:** Use a proper cache service with a lifetime, or clear the static in a request-finalization hook.

## A bootloader not listed in the Kernel never runs

Writing a bootloader without adding it to the Kernel's bootloader list means its bindings are never registered.

**Why:** The container silently lacks the binding, and resolution fails only when the service is first requested.

**Fix:** Add the bootloader to the Kernel `LOAD` / `APP` list so it boots with the application.
