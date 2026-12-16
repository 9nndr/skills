---
parent-skill: rate-limiting
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/security/rate-limiting/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Rate Limiting in PHP

## Keep the limiter check off the critical latency budget

A limiter that makes several Redis round trips per request, or that runs an
expensive sliding-log cleanup on every call, adds measurable latency to every
request on the hot path.

**Why:** The limiter runs before the real work on every request, so its cost is pure
overhead; multiple round trips or unbounded sorted-set growth degrade tail latency.

**Fix:** Collapse the check into one atomic round trip (Lua or pipelined `INCR`/`EXPIRE`),
bound the window structure, and reuse a persistent Redis connection.

## Fixed window allows a 2x burst at the boundary

A fixed-window counter that resets on the clock lets a client send the full quota
at the end of one window and again at the start of the next, briefly doubling the
effective rate.

**Why:** Developers assume "100 per minute" means at most 100 in any 60 seconds, but a
fixed window measures calendar minutes, not a rolling window.

**Fix:** Use a sliding-window counter (or sliding-log/weighted approximation) when boundary
bursts matter, and reserve fixed windows for tolerant, coarse limits.

## Non-atomic get-then-set undercounts under load

Reading the counter, checking it in PHP, then writing it back is a race: two
concurrent requests both read the same value and both pass, so the client exceeds
the limit under load.

**Why:** The check and the increment are separate operations across the network; without
atomicity the limiter is only approximate exactly when it matters — during a burst.

**Fix:** Use an atomic `INCR` (with `EXPIRE`) or a single Lua script so the increment and
limit check happen as one server-side operation.

## Trusting a spoofable client IP as the key

Keying the limiter on a raw `X-Forwarded-For` header (or the wrong proxy hop)
lets an attacker rotate the header value to get a fresh quota per request.

**Why:** `X-Forwarded-For` is client-controlled unless a trusted proxy sets it; naively
reading `$_SERVER['HTTP_X_FORWARDED_FOR']` trusts attacker input for the key.

**Fix:** Resolve the real client IP through your trusted-proxy configuration and take only
the hop your infrastructure sets, or key on an authenticated user id where possible.
