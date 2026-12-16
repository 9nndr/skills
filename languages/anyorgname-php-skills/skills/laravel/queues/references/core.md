---
parent-skill: queues
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/queues/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Laravel Queues

## Use job batching when you need aggregate completion

When many jobs form one logical unit and you need a completion or failure
callback, dispatch them with `Bus::batch([...])->then(...)->catch(...)`.

**Why:** Batching tracks progress and fires `then`/`catch`/`finally` once, which a bag of
independently dispatched jobs cannot provide.

## Throttle jobs against rate-limited dependencies

When a job calls a rate-limited API, apply middleware such as
`RateLimited` or `WithoutOverlapping` instead of sleeping inside the job.

**Why:** Queue middleware releases the job back with a delay under contention, keeping the
worker free instead of blocking it on a sleep and holding a slot.

## Use ShouldBeUnique to prevent duplicate concurrent jobs

When the same job must not run twice concurrently (e.g. rebuild-cache for one
model), implement `ShouldBeUnique` and set `uniqueId()` and `uniqueFor()`.

**Why:** Without a uniqueness lock, rapid dispatches enqueue duplicates that race and waste
work or corrupt shared state.
