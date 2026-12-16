---
parent-skill: rate-limiter
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/rate-limiter/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Symfony Rate Limiter

## Consuming tokens more than once per request

Calling `consume()` in both a listener and the controller, or in a retry loop,
double-charges the budget and rejects clients far earlier than the configured limit.

**Why:** Every `consume()` decrements the counter and hits the store, so duplicate consumes
both waste a round-trip and understate the real allowance.

**Fix:** Consume exactly once per request, cache the returned `RateLimit`, and reuse it for
the headers instead of consuming again.

## Limit multiplied by the worker count

Backing a limiter with APCu or another per-process cache means each PHP-FPM worker
keeps its own counter, so a "10 per minute" limit effectively becomes 10 times the
number of workers.

**Why:** The counter must be shared for the cap to be global; a per-process store isolates
counts to each worker and the aggregate limit balloons.

**Fix:** Configure the limiter's storage to a shared Redis-backed cache pool so all workers
and servers decrement the same budget.

## Redis outage silently disables throttling

If the storage backend throws when unreachable and the exception is swallowed, the
limiter can effectively fail open, leaving a login or API endpoint unthrottled
during a Redis outage.

**Why:** The limiter depends on the store to read and write counts; when the store is down the
default behavior may not match the fail mode you actually want.

**Fix:** Choose the fail mode deliberately — fail closed for security-critical endpoints —
and add monitoring so a store outage is visible rather than a silent bypass.
