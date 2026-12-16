---
name: rate-limiting
description: >-
  Throttle requests and jobs in Laravel — define named limiters with the RateLimiter facade, apply
  the throttle middleware per route and per user, back limits with Redis for accuracy at scale,
  return correct 429 responses, and set dynamic per-plan limits. Use when the user needs per-user,
  per-IP, or dynamic per-plan rate limits defined with the RateLimiter facade; the user is choosing
  a rate-limit store (Redis vs the default cache) or debugging 429 responses and Retry-After
  headers; the user wants to throttle requests to a route or API with the throttle middleware or a
  named limiter. Keywords: rate-limiting, throttle, ratelimiter, middleware, redis, cache,
  performance, named-limiters, 429, api, input, laravel.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '2'
  pack: laravel
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=8.1'
  framework: laravel
  framework-min: '10.0'
  framework-max: 12.x
  tags:
    - rate-limiting
    - throttle
    - ratelimiter
    - middleware
    - redis
    - cache
    - performance
    - named-limiters
    - '429'
    - api
    - input
    - laravel
  requires:
    - databases/redis
  related:
    - security/rate-limiting
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
  contract:
    contractVersion: 1
    inputs: 1
    outputs: 1
    confidence: 0.9
    risk: low
    produces:
      - ratelimit.configured
    requires: []
---

<!-- generated: do not edit — source: knowledge/atoms/laravel/rate-limiting/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Laravel Rate Limiting

## When to use

- The user needs per-user, per-IP, or dynamic per-plan rate limits defined with the RateLimiter facade.
- The user is choosing a rate-limit store (Redis vs the default cache) or debugging 429 responses and Retry-After headers.
- The user wants to throttle requests to a route or API with the throttle middleware or a named limiter.

## When NOT to use

- Do not use rate limiting to authenticate or authorize callers; use auth guards and policies for identity, and rate limiting only to cap request volume.
- Do not use HTTP throttle middleware to pace queued jobs against a rate-limited API; use queue rate-limiting middleware such as RateLimited on the job instead.

## Core guidance

- **Key limiters by user id, falling back to IP** — In `RateLimiter::for`, key the limit by the authenticated user id and fall back
to the request IP for guests (`$request->user()?->id ?: $request->ip()`).
- **Define named limiters instead of inline throttle numbers** — Register named limiters with `RateLimiter::for('api', ...)` and apply
`throttle:api`, rather than scattering `throttle:60,1` literals across routes.
- **Back rate limits with Redis across multiple servers** — When the app runs on more than one web server, set the cache store used by the
limiter to Redis so counters are shared, not the per-node `file` or `array`
store.

## Decision Engine

> Walk this section before choosing an implementation path.

```text
Where does the app run — many servers, a single server, or a non-HTTP hot path —
and how strict must the shared count be?

├── Single server or an already-shared cache store: → default cache store — the RateLimiter uses the app's configured cache; fine on one
server or when that cache (database, memcached) is already shared and fast enough.

├── A login attempt, command, or method rather than a route: → RateLimiter facade — guard the action with `RateLimiter::attempt` or
`tooManyAttempts`; the throttle middleware only runs on routes, so non-route
paths call the facade directly (still backed by the chosen cache store).

├── Local development or automated tests only: → array store — in-memory counters reset each request lifecycle; use only in local
dev and tests, never in production where counts must persist across requests.

└── Multiple web servers needing one shared, accurate count: → redis store — a shared Redis cache keeps one atomic counter across all servers, so
the global limit is enforced exactly; the default choice for multi-server apps.

```

**Full engine:** [references/decision-engine.md](references/decision-engine.md) — Decision Tree, Priority Matrix, Decision Table.

## Workflows

### Workflow: Named Limiter

```text
Progress:
- [ ] In a service provider's `boot`, call `RateLimiter::for('api', fn (Request $r) =>
Limit::perMinute(60)->by($r->user()?->id ?: $r->ip()))`
- [ ] Attach the limiter with `Route::middleware('throttle:api')` on the route group so
every endpoint in it shares the named policy
- [ ] Chain `->response(fn () => response()->json(['message' => 'Too many requests'],
429))` on the Limit so throttled API calls get a JSON body plus Retry-After
```

1. In a service provider's `boot`, call `RateLimiter::for('api', fn (Request $r) =>
Limit::perMinute(60)->by($r->user()?->id ?: $r->ip()))`.
   - Verify: The limiter name resolves and keys by user id with an IP fallback.
2. Attach the limiter with `Route::middleware('throttle:api')` on the route group so
every endpoint in it shares the named policy.
   - Verify: `php artisan route:list` shows throttle:api on the group and a burst returns 429.
3. Chain `->response(fn () => response()->json(['message' => 'Too many requests'],
429))` on the Limit so throttled API calls get a JSON body plus Retry-After.
   - Verify: Exceeding the limit returns JSON 429 with Retry-After and X-RateLimit-* headers.

### Workflow: Redis Store

```text
Progress:
- [ ] Install phpredis or predis and set `CACHE_STORE=redis` (or a dedicated limiter
store) so the RateLimiter's counters live in Redis
- [ ] Send requests through two app servers behind the load balancer and confirm the
combined count trips the limit, proving the counter is shared in Redis
- [ ] Use a separate cache prefix or Redis database for limiter keys, and configure
trusted proxies so `request()->ip()` is the real client behind a load balancer
```

1. Install phpredis or predis and set `CACHE_STORE=redis` (or a dedicated limiter
store) so the RateLimiter's counters live in Redis.
   - Verify: `config('cache.default')` is redis and counters appear as keys in Redis.
2. Send requests through two app servers behind the load balancer and confirm the
combined count trips the limit, proving the counter is shared in Redis.
   - Verify: The limit trips at the same total across both servers, not once per node.
3. Use a separate cache prefix or Redis database for limiter keys, and configure
trusted proxies so `request()->ip()` is the real client behind a load balancer.
   - Verify: Limiter keys do not collide with app cache and IP-keyed limits use the real client IP.

## Best practices

- Customize the limiter's `response()` callback to return a JSON 429 body with a
clear message, and rely on the automatic `Retry-After` and
`X-RateLimit-*` headers so clients can back off
- For non-route hot paths (login attempts, a console command, a service method)
guard the action with `RateLimiter::attempt()` or `tooManyAttempts()` instead of
the HTTP throttle middleware
- Return a `Limit` computed from the caller in the limiter closure (e.g

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| One global limit for auth and public endpoints alike | A loose global limit lets credential-stuffing and brute-force attacks run at nearly full speed against auth endpoints. | Give sensitive endpoints their own strict limiter keyed by identifier, separate from the general API limit. |
| Scattering throttle:60,1 literals across routes | Duplicated literals drift apart, hide the real policy, and make per-plan limits impossible to reason about. | Define one named limiter with RateLimiter::for and apply throttle:name so the policy lives in a single place. |
| Hand-rolling rate limits with sleeps or DB counters | Home-grown throttles race under concurrency, block worker or request threads on<br>sleep, and miss the Retry-After and 429 handling Laravel provides. | Use `RateLimiter::attempt`/`tooManyAttempts` or the throttle middleware backed by<br>Redis so the counter is atomic and the 429 response is correct. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Debugging

1. **Keying by user id crashes for guests** — Guests have no authenticated user, so an unguarded user-id key either errors or lumps all guests together. Fix: Use `->by($request->user()?->id ?: $request->ip())` so authenticated callers key
by id and guests fall back to their IP.
2. **IP limits throttle everyone behind a proxy** — Every request appears to come from the proxy, collapsing per-IP limits into a single global bucket. Fix: Configure trusted proxies (and the correct forwarded headers) so the real client
IP is used, or key the limiter by user id where a user is authenticated.
3. **throttle:name with no registered limiter passes silently** — An unknown named limiter resolves to no limit, so the middleware is effectively a no-op. Fix: Register every named limiter in a service provider's boot and assert in a test
that a burst against the route returns 429.
4. **Per-node cache multiplies the effective limit** — A non-shared store keeps independent counters, so the global limit is silently multiplied by the server count. Fix: Set the cache (or a dedicated limiter store) to Redis so every server increments
the same counter and the cap is enforced globally.

## Performance notes

- **Per-node cache multiplies the effective limit** — With a `file` or `array` cache store and several web servers, each node counts
hits locally, so a 60/min limit becomes 60 per server.
- **Back rate limits with Redis across multiple servers** — When the app runs on more than one web server, set the cache store used by the
limiter to Redis so counters are shared, not the per-node `file` or `array`
store.

## Production checklist

- [ ] Throttled requests return a 429 with Retry-After and X-RateLimit-* headers, and API limiters return JSON rather than an HTML error page.
- [ ] Login, password-reset, and OTP endpoints have their own strict limiter keyed by identifier so credential-stuffing is throttled.
- [ ] Behind a load balancer or CDN, trusted proxies are configured so request()->ip() reflects the real client and IP-keyed limits are not all one address.
- [ ] Authenticated limiters key by user id with an IP fallback for guests, so shared-proxy users are not throttled as one caller.
- [ ] Rate limits are defined as named limiters and applied as throttle:name, not duplicated as throttle:60,1 literals across routes.
- [ ] On multi-server deployments the rate-limit store is Redis (or another shared cache), never a per-node file or array store.

## Version notes

- **CACHE_STORE env key naming across versions** — Laravel 11 renamed the cache env key to `CACHE_STORE` (from `CACHE_DRIVER` in
10.x), which is the store the RateLimiter uses; set it to redis for shared,
accurate limits on 10.x–12.x.
- **RateLimiter facade and named limiters from Laravel 8** — The `RateLimiter` facade with `RateLimiter::for` named limiters and the
`Limit::perMinute` builder has been available since Laravel 8 and is supported
across the 10.x–12.x range; earlier apps configured throttle only inline.

## Security

- **Rate-limit auth endpoints and derive keys from trusted input** — Put strict, separate limiters on login, password-reset, and OTP endpoints keyed
by a stable identifier, and only key limiters by client-supplied values (IP,
headers) once trusted proxies are configured so they cannot be spoofed.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/laravel/rate-limiting.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/decision-engine.md](references/decision-engine.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Prerequisites:** [databases/redis](../../databases/redis/SKILL.md)  
**Related:** [security/rate-limiting](../../security/rate-limiting/SKILL.md)  

<!-- graph-fragment: graph/fragments/laravel/rate-limiting.yaml -->

## Skill contract

**Produces:** `ratelimit.configured`  
**Risk:** low · **Confidence:** 0.9

<!-- contract-fragment: contracts/fragments/laravel/rate-limiting.yaml -->
