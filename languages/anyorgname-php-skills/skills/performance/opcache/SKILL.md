---
name: opcache
description: >-
  Configure and operate PHP OPcache for production — sizing memory and the interned-strings buffer,
  disabling timestamp validation, and preloading to cut per-request compilation to near zero. Use
  when the user sees OPcache evictions, an out-of-memory cache, low hit rate, or stale code after a
  deploy, and needs to diagnose and fix it; the user wants to preload framework and hot application
  classes at server start so they are compiled once and shared across every request; the user is
  configuring OPcache for a production PHP-FPM app and needs the right memory, timestamp-validation,
  and interned-string settings. Keywords: opcache, performance, preloading, validate-timestamps,
  opcache-memory, jit, php-fpm, deployment.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '1'
  pack: performance
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=7.4'
  tags:
    - opcache
    - performance
    - preloading
    - validate-timestamps
    - opcache-memory
    - jit
    - php-fpm
    - deployment
    - development
    - data-cache
    - thrashing
    - cli
  related:
    - performance/n-plus-one
    - performance/query-optimization
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/performance/opcache/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# PHP OPcache

## When to use

- The user sees OPcache evictions, an out-of-memory cache, low hit rate, or stale
code after a deploy, and needs to diagnose and fix it.
- The user wants to preload framework and hot application classes at server start
so they are compiled once and shared across every request.
- The user is configuring OPcache for a production PHP-FPM app and needs the right
memory, timestamp-validation, and interned-string settings.

## When NOT to use

- Do not disable timestamp validation or enable preloading on a local dev box
where you edit files and expect changes to appear on the next request.
- Do not use OPcache to cache query results, API responses, or computed values —
it caches compiled PHP bytecode, not application data.

## Core guidance

- **Preload framework and hot classes, not the whole app** — Point `opcache.preload` at a script that loads the framework core and your
hottest, stable classes. Preload the shared, rarely-changing code — not every
file — because preloaded code only refreshes on an FPM restart.
- **Size memory and max_accelerated_files to fit the codebase** — Set `opcache.memory_consumption` and `opcache.max_accelerated_files` above the
actual number and size of PHP files (round the file count up to the next prime),
and verify the used memory and cached-scripts count leave headroom.
- **Disable validate_timestamps in production and reset on deploy** — Set `opcache.validate_timestamps=0` in production so PHP never stats files, and
make deploys atomic (symlink swap) followed by an explicit
`opcache_reset()`/FPM reload to load the new code.

## Quick recipe

1. Enable OPcache and set `memory_consumption`, `max_accelerated_files` (above the
file count), `interned_strings_buffer`, and `validate_timestamps=0` in the
production php.ini. (verify: `php -i | grep opcache` shows the values and `opcache.enable => On`.)
2. Point `opcache.preload` at a script that requires the framework bootstrap and
hot classes, and set `opcache.preload_user` to the FPM user so preload runs. (verify: `opcache_get_status()['preload_statistics']['num_functions']` is non-zero after start.)
3. Deploy by swapping a release symlink then reloading PHP-FPM (restart when
preload changed), and monitor hit rate, `cache_full`, and restart counts from
`opcache_get_status()`. (verify: A deploy serves new code immediately after reload and the hit rate stays above ~99% under load.)

## Best practices

- Increase `opcache.interned_strings_buffer` (e.g
- Treat the PHP 8 JIT (`opcache.jit`) as a compute optimization: it helps CPU-bound
numeric work but rarely moves typical I/O-bound web requests
- Track `opcache_get_status()` — aim for a hit rate above ~99%, watch
`cache_full`, `num_cached_scripts` against the limit, and
`oom_restarts`/`hash_restarts`

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Shipping production with OPcache disabled | Without OPcache each request re-parses and re-compiles all included files, a large avoidable CPU cost. | Enable OPcache with adequate memory in every production and staging image, and<br>assert it is on during a smoke test. |
| Preloading the entire application including volatile code | Over-preloading trades startup memory and deploy friction for classes that rarely run. | Preload the framework core and a curated set of hot, stable classes; leave<br>volatile or rarely-used code to normal autoloading. |
| Calling opcache_reset() from application code per request | A mid-traffic reset triggers a global recompilation storm, spiking latency for all concurrent requests. | Reset only from the deploy pipeline (or via FPM reload) exactly once per release,<br>never from application request code. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **Undersized cache thrashes and recompiles every request** — When `memory_consumption` or `max_accelerated_files` is too small, OPcache fills,
flushes, and recompiles constantly, so latency is worse than with no cache. Fix: Raise the limits above the real file count and total compiled size, watch
`cache_full` and hit rate in `opcache_get_status()`, and add headroom.
2. **Assuming OPcache speeds up CLI or one-off scripts** — OPcache is disabled for the CLI SAPI by default, and even enabled it re-warms per
process, so long batch or artisan scripts get little benefit from it. Fix: Focus OPcache tuning on the FPM/web SAPI; for CLI throughput use preloading in a
persistent worker runtime (Octane/RoadRunner) rather than expecting CLI OPcache gains.
3. **Preloaded code only refreshes on an FPM restart** — Preloaded classes are linked into the master process at startup, so editing a
preloaded file does nothing until PHP-FPM is fully restarted — an
`opcache_reset()` does not reload preload. Fix: Restart PHP-FPM as part of the deploy when preloaded files change, and preload
only stable code that changes at release cadence.
4. **Stale code served after deploy with validate_timestamps off** — With `validate_timestamps=0`, a deploy that overwrites files in place leaves
OPcache serving the old bytecode until it is reset, so users get the previous version. Fix: Deploy atomically by swapping a release symlink and then reload PHP-FPM (or call
`opcache_reset()`); never edit files in place under a live cache.

## Version notes

- **Preloading arrived in 7.4, JIT in 8.0** (PHP >=7.4) — `opcache.preload` is available from PHP 7.4; the OPcache JIT (`opcache.jit`,
`opcache.jit_buffer_size`) is new in PHP 8.0. Enabling JIT on 7.4 is ignored,
and preload config is silently unused before 7.4.

## Security

- **Restrict opcache_reset and status endpoints** — Do not expose an unauthenticated web endpoint that calls `opcache_reset()` or
dumps `opcache_get_status()`, and set `opcache.restrict_api` to the trusted
path so only your tooling can flush the cache.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/performance/opcache.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [performance/n-plus-one](../../performance/n-plus-one/SKILL.md), [performance/query-optimization](../../performance/query-optimization/SKILL.md)  

<!-- graph-fragment: graph/fragments/performance/opcache.yaml -->
