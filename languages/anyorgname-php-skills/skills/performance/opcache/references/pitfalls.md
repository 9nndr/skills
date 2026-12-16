---
parent-skill: opcache
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/performance/opcache/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: PHP OPcache

## Undersized cache thrashes and recompiles every request

When `memory_consumption` or `max_accelerated_files` is too small, OPcache fills,
flushes, and recompiles constantly, so latency is worse than with no cache.

**Why:** A cache that cannot hold the working set spends its time evicting and recompiling instead of serving opcodes.

**Fix:** Raise the limits above the real file count and total compiled size, watch
`cache_full` and hit rate in `opcache_get_status()`, and add headroom.

## Assuming OPcache speeds up CLI or one-off scripts

OPcache is disabled for the CLI SAPI by default, and even enabled it re-warms per
process, so long batch or artisan scripts get little benefit from it.

**Why:** Each CLI invocation is a fresh process, so the shared bytecode cache does not persist between runs.

**Fix:** Focus OPcache tuning on the FPM/web SAPI; for CLI throughput use preloading in a
persistent worker runtime (Octane/RoadRunner) rather than expecting CLI OPcache gains.

## Preloaded code only refreshes on an FPM restart

Preloaded classes are linked into the master process at startup, so editing a
preloaded file does nothing until PHP-FPM is fully restarted — an
`opcache_reset()` does not reload preload.

**Why:** Preload runs once at server start; a plain cache reset leaves the old preloaded definitions in memory.

**Fix:** Restart PHP-FPM as part of the deploy when preloaded files change, and preload
only stable code that changes at release cadence.

## Stale code served after deploy with validate_timestamps off

With `validate_timestamps=0`, a deploy that overwrites files in place leaves
OPcache serving the old bytecode until it is reset, so users get the previous version.

**Why:** OPcache never re-checks file mtimes, so it keeps the cached opcodes until an explicit reset.

**Fix:** Deploy atomically by swapping a release symlink and then reload PHP-FPM (or call
`opcache_reset()`); never edit files in place under a live cache.
