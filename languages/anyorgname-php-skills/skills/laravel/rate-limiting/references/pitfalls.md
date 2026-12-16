---
parent-skill: rate-limiting
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/rate-limiting/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Laravel Rate Limiting

## Keying by user id crashes for guests

Calling `->by($request->user()->id)` on a route that allows guests throws a null
error, or silently keys every guest under an empty string.

**Why:** Guests have no authenticated user, so an unguarded user-id key either errors or lumps all guests together.

**Fix:** Use `->by($request->user()?->id ?: $request->ip())` so authenticated callers key
by id and guests fall back to their IP.

## IP limits throttle everyone behind a proxy

Behind a load balancer or CDN without trusted proxies configured,
`request()->ip()` returns the proxy address, so all users share one IP key.

**Why:** Every request appears to come from the proxy, collapsing per-IP limits into a single global bucket.

**Fix:** Configure trusted proxies (and the correct forwarded headers) so the real client
IP is used, or key the limiter by user id where a user is authenticated.

## throttle:name with no registered limiter passes silently

Applying `throttle:reports` when no `RateLimiter::for('reports', ...)` is
registered does not throttle as expected, so the endpoint runs unlimited.

**Why:** An unknown named limiter resolves to no limit, so the middleware is effectively a no-op.

**Fix:** Register every named limiter in a service provider's boot and assert in a test
that a burst against the route returns 429.

## Per-node cache multiplies the effective limit

With a `file` or `array` cache store and several web servers, each node counts
hits locally, so a 60/min limit becomes 60 per server.

**Why:** A non-shared store keeps independent counters, so the global limit is silently multiplied by the server count.

**Fix:** Set the cache (or a dedicated limiter store) to Redis so every server increments
the same counter and the cap is enforced globally.
