---
parent-skill: cycle-orm
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/spiral/cycle-orm/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Spiral Cycle ORM

## persist without run does not write

Calling `persist()` without a following `run()` stages the change but never commits it.

**Why:** The entity looks saved in memory, yet nothing is written, so the row is silently missing after the request.

**Fix:** Always follow staged `persist()`/`delete()` calls with `$em->run()` to commit the unit of work.

## Lazy relation access in a loop is N+1

Reading a lazy relation inside a loop over parents triggers one query per parent.

**Why:** The N+1 pattern multiplies latency and DB load and is the most common Cycle performance regression.

**Fix:** Eager-load the relation with `->load('relation')` on the select before iterating.

## Identity map entities persist across worker requests

A long-lived ORM/heap held across requests in a RoadRunner worker can serve stale entities.

**Why:** Under a persistent worker, entities retained in the identity map are not refreshed and may lag the database.

**Fix:** Use a request-scoped ORM/entity manager and clean the heap between requests.
