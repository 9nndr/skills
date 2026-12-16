---
parent-skill: performance
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/audit/performance/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Performance Audit

## Recommending a cache without an invalidation plan

A caching finding that omits how and when the entry is invalidated risks serving
stale data, turning a performance win into a correctness bug.

**Why:** Cache invalidation is the hard part; a cache with no invalidation strategy ships stale reads.

**Fix:** Every caching finding must state a TTL or an event-based invalidation and note the
staleness the business can tolerate.

## Recommending eager loading everywhere

Blanket "eager-load all relations" advice over-fetches columns and rows the request
never uses, trading an N+1 for one huge query and higher memory.

**Why:** Eager loading unused relations wastes IO and memory and can be slower than the N+1 it replaced.

**Fix:** Recommend eager loading only the relations the code path actually reads, and select
the needed columns; measure the before/after query count and payload.

## Guessing the bottleneck without profiling

Raising performance findings from reading code alone, with no query log, EXPLAIN, or
profiler data, produces confident but frequently wrong bottleneck claims.

**Why:** The real hot path is often not where it looks; unmeasured findings misdirect effort and lower confidence.

**Fix:** Attach a measurement to each finding (query count, EXPLAIN, timing) and lower the
confidence rating when only static reasoning is available.
