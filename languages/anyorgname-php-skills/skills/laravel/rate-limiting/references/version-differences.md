---
parent-skill: rate-limiting
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/rate-limiting/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Laravel Rate Limiting

## Notes

- **CACHE_STORE env key naming across versions** — Laravel 11 renamed the cache env key to `CACHE_STORE` (from `CACHE_DRIVER` in
10.x), which is the store the RateLimiter uses; set it to redis for shared,
accurate limits on 10.x–12.x.
- **RateLimiter facade and named limiters from Laravel 8** — The `RateLimiter` facade with `RateLimiter::for` named limiters and the
`Limit::perMinute` builder has been available since Laravel 8 and is supported
across the 10.x–12.x range; earlier apps configured throttle only inline.
