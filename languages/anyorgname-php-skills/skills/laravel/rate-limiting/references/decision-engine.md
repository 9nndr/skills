---
parent-skill: rate-limiting
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/rate-limiting/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: Laravel Rate Limiting

> Walk this engine before choosing an implementation path.

## Decision Tree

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

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | Redis | You run multiple web servers or workers and need one atomic, low-latency counter<br>so the global limit is enforced exactly. | You have no Redis instance and run a single server where the existing cache is<br>already shared and fast enough. |
| 2 | Default cache (database/memcached) | A single server, or an already-shared cache like memcached or database, and you<br>do not want to add Redis just for rate limiting. | You need the lowest latency at high request rates or run many servers where only<br>Redis gives an atomic shared counter. |
| 3 | RateLimiter facade (attempt) | The thing to limit is not a route — a login attempt, a console command, or an<br>internal method — where the middleware never runs. | The limit applies to a normal HTTP route, where the throttle middleware is<br>simpler and returns the 429 automatically. |
| 4 | Array (in-memory) | Local development or a test that wants deterministic, isolated counters that<br>reset each request. | Any production or staging environment — in-memory counts do not persist across<br>requests, so nothing is actually limited. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| Unrelated users are throttled together because the limiter keys by<br>`request()->ip()` and trusted proxies are not configured, so every IP is the<br>load balancer's. | Configure trusted proxies so the real client IP is used, or key the limiter by<br>the authenticated user id where a user is present. | Distinct clients get independent budgets and request()->ip() shows the real client. |
| A limiter throws "attempt to read property id on null" on a guest-accessible<br>route because it calls `->by($request->user()->id)` without a fallback. | Change the key to `->by($request->user()?->id ?: $request->ip())` so guests key<br>by IP and authenticated callers key by id. | Guests are throttled by IP without error and authenticated callers key by id. |
| API clients receive an HTML "Too Many Requests" page instead of JSON on 429, so<br>they cannot parse the error or find the retry delay. | Add a `response()` callback on the Limit that returns a JSON 429 body, and rely<br>on the automatic Retry-After and X-RateLimit-* headers. | A throttled API call returns a JSON 429 with Retry-After and rate-limit headers. |
| A route with `throttle:reports` never returns 429 because no limiter named<br>reports is registered, so the middleware resolves to no limit. | Register the named limiter in a service provider's boot and confirm the name in<br>`route:list` matches the throttle argument. | A burst against the route returns 429 and route:list shows the correct limiter name. |
| Callers get through at roughly N times the configured limit on an N-server<br>deployment because the limiter uses a per-node file or array cache store. | Switch the cache (or a dedicated limiter store) to Redis so all servers share one<br>atomic counter, then re-test across nodes. | The limit trips at the same total across all servers, not once per node. |
