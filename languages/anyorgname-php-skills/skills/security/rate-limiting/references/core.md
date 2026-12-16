---
parent-skill: rate-limiting
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/security/rate-limiting/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Rate Limiting in PHP

## Choose a deliberate fail-open or fail-closed mode

Decide explicitly what happens when the counter store is unreachable — fail open
(allow traffic) for availability-critical public paths, or fail closed (block) for
sensitive endpoints like login — and log the degraded state.

**Why:** Leaving the behavior undefined means a Redis outage silently either drops all
traffic or removes the protection; the right choice depends on the endpoint's risk.

## Add progressive backoff and lockout for auth endpoints

For login and other credential checks, escalate on repeated failures — increase
the delay or temporarily lock the account/IP after N failed attempts — on top of
a flat request-rate limit.

**Why:** A flat per-window limit still allows steady low-rate guessing; progressive
backoff and lockout make sustained credential attacks impractical without
punishing legitimate users much.

## Signal limits with 429 and Retry-After

When a client exceeds the limit, respond `429 Too Many Requests` with a
`Retry-After` header (and optionally `RateLimit-*` headers), never a generic 500
or a silent drop.

**Why:** A correct 429 plus `Retry-After` tells well-behaved clients exactly when to retry,
keeps error dashboards clean, and avoids leaking whether the limit was internal or
a crash.
