---
parent-skill: opcache
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/performance/opcache/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: PHP OPcache

## Raise the interned strings buffer for large frameworks

Increase `opcache.interned_strings_buffer` (e.g. 16–32 MB) for large frameworks
so class, method, and constant names are deduplicated in shared memory rather
than spilling.

**Why:** A small interned-strings buffer forces string duplication across the cache,
wasting OPcache memory and reducing how many scripts fit.

## Enable OPcache JIT only after measuring a real gain

Treat the PHP 8 JIT (`opcache.jit`) as a compute optimization: it helps CPU-bound
numeric work but rarely moves typical I/O-bound web requests. Benchmark before
and after, and leave it off if it does not help.

**Why:** JIT adds warmup and complexity; for request/response apps dominated by DB and
network time it often yields no measurable improvement.

## Monitor hit rate and cache-full restarts

Track `opcache_get_status()` — aim for a hit rate above ~99%, watch
`cache_full`, `num_cached_scripts` against the limit, and
`oom_restarts`/`hash_restarts`. Restarts under load mean the cache is undersized.

**Why:** A silent cache-full triggers a full flush and recompilation storm; monitoring
catches it before it degrades every request.
