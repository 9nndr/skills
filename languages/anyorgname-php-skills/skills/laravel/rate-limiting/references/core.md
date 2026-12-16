---
parent-skill: rate-limiting
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/rate-limiting/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Laravel Rate Limiting

## Shape the 429 response and Retry-After header

Customize the limiter's `response()` callback to return a JSON 429 body with a
clear message, and rely on the automatic `Retry-After` and
`X-RateLimit-*` headers so clients can back off.

**Why:** Clients need a machine-readable 429 with Retry-After to back off correctly; a
bare 429 or an HTML error page breaks API consumers.

## Use RateLimiter::attempt for non-HTTP hot paths

For non-route hot paths (login attempts, a console command, a service method)
guard the action with `RateLimiter::attempt()` or `tooManyAttempts()` instead of
the HTTP throttle middleware.

**Why:** The throttle middleware only runs on routes, so protecting a method or command
requires calling the RateLimiter facade directly.

## Return dynamic limits from the limiter closure

Return a `Limit` computed from the caller in the limiter closure (e.g. a higher
cap for premium plans) instead of hardcoding one number for everyone.

**Why:** Computing the Limit per caller lets one limiter serve free, pro, and internal
tiers without separate routes or duplicated middleware.
