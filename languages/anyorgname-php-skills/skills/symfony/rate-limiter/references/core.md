---
parent-skill: rate-limiter
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/rate-limiter/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Symfony Rate Limiter

## Key the limiter by a stable, attacker-resistant identity

Create each limiter with `->create($key)` using a stable identity — client IP,
authenticated user id, or both — and avoid keys an attacker can rotate freely, such
as a spoofable header alone.

**Why:** The key defines the throttling scope; a weak or trivially rotated key lets an
attacker sidestep the limit by changing the value on each request.

## Consume once per request to keep the store hot path cheap

Call `consume()` a single time per request on the hot path and reuse the returned
`RateLimit`, since every consume is a network round-trip to the shared store; use a
local cache adapter in front of Redis only if the policy tolerates slight drift.

**Why:** The limiter sits on every request to a protected endpoint, so extra store
round-trips add latency to the critical path and load the Redis instance
unnecessarily.

## Store limiter state in shared Redis, not local memory

Back the limiter with a shared store such as Redis (via a cache pool) so every
worker and server counts against the same budget; never use an in-process or
per-node store for a limit that must hold cluster-wide.

**Why:** A per-process store lets each PHP-FPM worker enforce the limit independently, so the
effective cap is multiplied by the worker count and abuse slips through.

## Reject over-limit requests with 429 and Retry-After

When `consume()` reports the limit is not accepted, return HTTP 429 and set a
`Retry-After` header from the limit's `getRetryAfter()`, rather than silently
dropping or delaying the request.

**Why:** A clear 429 with retry timing lets well-behaved clients back off correctly and makes
the throttling contract explicit instead of appearing as random failures.
