---
parent-skill: rate-limiter
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/rate-limiter/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Symfony Rate Limiter

## Recipe: Throttle An Endpoint

1. Under `framework.rate_limiter`, declare a named limiter with `policy: sliding_window`,
a `limit`, an `interval`, and a `cache_pool` backed by Redis.
   - Verify: `debug:container` shows a `limiter.<name>` factory service
2. Inject the generated `RateLimiterFactory`, create a limiter keyed by the client
identity, call `consume()`, and throw or return 429 when `isAccepted()` is false.
   - Verify: The eleventh request within the interval is rejected with 429
3. Set `X-RateLimit-Remaining` and `Retry-After` from the returned `RateLimit`, then
drive load from several workers to confirm the shared Redis store enforces one global
budget.
   - Verify: The remaining count decreases consistently regardless of which worker responds

## Recipe: Protect Login

1. Add `login_throttling` to the firewall with a `max_attempts` and `interval`, which
wires the built-in login rate limiter keyed by IP and username.
   - Verify: `debug:container` shows the login rate limiter registered for the firewall
2. Point the login throttling limiter at a Redis-backed cache pool so failed-attempt
counts are shared across every app server, not isolated per node.
   - Verify: Failed attempts from one server count against the same budget on another
3. Drive repeated failed logins to confirm the account is locked with a clear error
after `max_attempts`, then verify a successful login (or interval expiry) resets the
counter.
   - Verify: The N+1 failed attempt is blocked and a later valid login succeeds
