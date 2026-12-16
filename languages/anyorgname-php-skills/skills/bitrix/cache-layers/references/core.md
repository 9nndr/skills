---
parent-skill: cache-layers
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/bitrix/cache-layers/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Bitrix Cache Layers

## Scope tags narrowly to protect hit rate

Register the narrowest tags that reflect real dependencies (e.g. a single iblock
id) rather than a broad site-wide tag, so one edit does not flush unrelated caches.

**Why:** Over-broad tags turn every small change into a mass invalidation, collapsing the
cache hit rate and moving load back onto the database.

## Give every cache a stable, collision-free key and dir

Derive the cache id from all inputs that change the result and place entries in a
descriptive `initDir` (cache path) so unrelated caches never collide or clear each
other.

**Why:** A key that omits an input serves the wrong cached result; a shared dir makes
targeted clearing impossible and causes accidental mass invalidation.

## Keep $CACHE_MANAGER only for existing legacy cache code

Reach for the D7 `Data\Cache`/`ManagedCache` classes in new code and keep the
legacy global `$CACHE_MANAGER` (and `$GLOBALS['CACHE_MANAGER']`) only when editing
existing legacy cache logic.

**Why:** `$CACHE_MANAGER` is the procedural facade over managed cache; new code is clearer
and more testable using the namespaced D7 classes directly.

## Use ManagedCache for kernel-cleared DB-derived data

Use `\Bitrix\Main\Data\ManagedCache` for values derived from the database that
should be dropped whenever the kernel clears managed cache (e.g. on option or
structure changes), rather than a plain `Data\Cache` with a manual TTL.

**Why:** ManagedCache participates in the kernel's cache-clearing lifecycle, so it stays
consistent with option/agent/structure changes without bespoke invalidation.
