---
parent-skill: cache-layers
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/cache-layers/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Bitrix Cache Layers

## A site-wide tag destroys the cache hit rate

Tagging many caches with one broad tag (e.g. a whole iblock or the whole site)
means any single edit flushes them all, so the hit rate collapses and DB load spikes.

**Why:** Broad tags couple unrelated caches, turning small edits into mass invalidations.

**Fix:** Register the narrowest tag that reflects the real dependency (a single element or
section id) so edits clear only what actually changed.

## Empty or error result gets cached

If an error or empty query result is written into the cache, the failure is served
to every request until the entry expires.

**Why:** The cache does not know the result was invalid; it stores whatever was produced.

**Fix:** On error or empty branches call `abortDataCache()` (component: `AbortResultCache`)
so the bad result is never persisted.

## Incomplete cache key serves the wrong result

A cache id that omits an input (e.g. language or filter) returns one visitor's
result to another because both map to the same key.

**Why:** The cache keys on the id alone, so two logically different results collide.

**Fix:** Build the id from every input that affects the output and namespace entries under a
descriptive initDir so unrelated caches never share a key.

## Cached data goes stale because no tag was registered

A cache built with `Data\Cache` but no registered tag keeps serving old data after
an element edit until its TTL expires.

**Why:** Without a tag, nothing links the entry to the entity, so `clearByTag` never touches it.

**Fix:** Wrap the read in TaggedCache, `registerTag` for the entity/iblock, and clear by that
tag from the change handler.
