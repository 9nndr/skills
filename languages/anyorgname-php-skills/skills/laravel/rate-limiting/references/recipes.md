---
parent-skill: rate-limiting
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/rate-limiting/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Laravel Rate Limiting

## Recipe: Named Limiter

1. In a service provider's `boot`, call `RateLimiter::for('api', fn (Request $r) =>
Limit::perMinute(60)->by($r->user()?->id ?: $r->ip()))`.
   - Verify: The limiter name resolves and keys by user id with an IP fallback.
2. Attach the limiter with `Route::middleware('throttle:api')` on the route group so
every endpoint in it shares the named policy.
   - Verify: `php artisan route:list` shows throttle:api on the group and a burst returns 429.
3. Chain `->response(fn () => response()->json(['message' => 'Too many requests'],
429))` on the Limit so throttled API calls get a JSON body plus Retry-After.
   - Verify: Exceeding the limit returns JSON 429 with Retry-After and X-RateLimit-* headers.

## Recipe: Redis Store

1. Install phpredis or predis and set `CACHE_STORE=redis` (or a dedicated limiter
store) so the RateLimiter's counters live in Redis.
   - Verify: `config('cache.default')` is redis and counters appear as keys in Redis.
2. Send requests through two app servers behind the load balancer and confirm the
combined count trips the limit, proving the counter is shared in Redis.
   - Verify: The limit trips at the same total across both servers, not once per node.
3. Use a separate cache prefix or Redis database for limiter keys, and configure
trusted proxies so `request()->ip()` is the real client behind a load balancer.
   - Verify: Limiter keys do not collide with app cache and IP-keyed limits use the real client IP.
