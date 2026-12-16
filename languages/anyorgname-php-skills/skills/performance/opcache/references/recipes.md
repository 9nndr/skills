---
parent-skill: opcache
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/performance/opcache/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: PHP OPcache

## Recipe: Production Opcache

1. Enable OPcache and set `memory_consumption`, `max_accelerated_files` (above the
file count), `interned_strings_buffer`, and `validate_timestamps=0` in the
production php.ini.
   - Verify: `php -i | grep opcache` shows the values and `opcache.enable => On`.
2. Point `opcache.preload` at a script that requires the framework bootstrap and
hot classes, and set `opcache.preload_user` to the FPM user so preload runs.
   - Verify: `opcache_get_status()['preload_statistics']['num_functions']` is non-zero after start.
3. Deploy by swapping a release symlink then reloading PHP-FPM (restart when
preload changed), and monitor hit rate, `cache_full`, and restart counts from
`opcache_get_status()`.
   - Verify: A deploy serves new code immediately after reload and the hit rate stays above ~99% under load.
