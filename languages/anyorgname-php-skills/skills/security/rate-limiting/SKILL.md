---
name: rate-limiting
description: >-
  Enforce rate limiting as a security control in PHP — token bucket, sliding window, and fixed
  window algorithms backed by Redis counters, scoped per IP, user, or endpoint to defend against
  brute-force and credential stuffing, with correct 429 and Retry-After responses. Use when the user
  needs to slow or block brute-force login attempts or credential-stuffing against a PHP
  authentication endpoint; the user must choose a rate-limiting algorithm — token bucket, sliding
  window, or fixed window — or a Redis-backed counter design for throttling; the user wants to rate
  limit or throttle requests to a PHP endpoint or API, capping how many calls a client may make in a
  time window. Keywords: rate-limiting, throttling, security, auth, input, brute-force, redis,
  cache, sliding-window, token-bucket.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '2'
  pack: security
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=7.4'
  php-max: '8.4'
  tags:
    - rate-limiting
    - throttling
    - security
    - auth
    - input
    - brute-force
    - redis
    - cache
    - sliding-window
    - token-bucket
    - cdn
    - validation
  related:
    - databases/redis
    - laravel/rate-limiting
    - security/owasp-top-10-php
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
  contract:
    contractVersion: 1
    inputs: 1
    outputs: 1
    confidence: 0.9
    risk: medium
    produces:
      - ratelimit.security-configured
    requires:
      - cache.redis-configured
---

<!-- generated: do not edit — source: knowledge/atoms/security/rate-limiting/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Rate Limiting in PHP

## When to use

- The user needs to slow or block brute-force login attempts or credential-stuffing
against a PHP authentication endpoint.
- The user must choose a rate-limiting algorithm — token bucket, sliding window, or
fixed window — or a Redis-backed counter design for throttling.
- The user wants to rate limit or throttle requests to a PHP endpoint or API,
capping how many calls a client may make in a time window.

## When NOT to use

- Do not build application-level rate limiting when a coarse, purely volumetric
cap at the CDN, load balancer, or web server already meets the requirement.
- Do not use rate limiting to fix malformed or malicious payloads — throttling caps
frequency, not content; use input validation and authorization for those.

## Core guidance

- **Update Redis counters atomically to stay correct and fast** — Increment and expire the counter in one atomic operation — `INCR` plus `EXPIRE`
in a pipeline/MULTI, or a single Lua script — so concurrent requests cannot
read-modify-write past the limit, and keep the check to one round trip.
- **Pick the algorithm from burst tolerance and boundary accuracy** — Use a sliding window when you need accurate limits without a burst at the window
edge, a token bucket when you want to allow controlled bursts up to a capacity,
and a fixed window only when a small double-rate spike at the boundary is
acceptable.
- **Scope the limiter key to the abuse you are stopping** — Build the counter key from the dimension you want to bound — per IP for anonymous
abuse, per user/account for authenticated abuse, per endpoint for expensive
routes — and combine dimensions (e.g. IP + username) for login.

## Decision Engine

> Walk this section before choosing an implementation path.

```text
Do you need accurate rolling limits, controlled bursts, coarse cheap caps, or just edge protection?
├── You only need a crude global volumetric cap: → Apply a coarse limit at the CDN, load balancer, or web server instead of in the app.
├── A small boundary spike is acceptable and simplicity matters: → Use a fixed-window counter (single INCR + EXPIRE), accepting a 2x edge burst.
├── You need an accurate limit with no boundary burst: → Use a sliding-window counter backed by an atomic Redis operation.
└── You want to allow short bursts up to a capacity: → Use a token-bucket limiter with a refill rate and a burst capacity.
```

**Full engine:** [references/decision-engine.md](references/decision-engine.md) — Decision Tree, Priority Matrix, Decision Table.

## Workflows

### Workflow: Login Brute Force Defense

```text
Progress:
- [ ] Build two counters for the login route — one per resolved client IP and one per
submitted username — so both single-IP spraying and single-account guessing are
bounded
- [ ] Count only failed attempts, add an increasing delay after a few failures, and
temporarily lock the key after a threshold; reset the counter on a successful
login
- [ ] On lockout return `429` with `Retry-After` using the same generic wording for
known and unknown accounts, and log the throttled attempts for monitoring
```

1. Build two counters for the login route — one per resolved client IP and one per
submitted username — so both single-IP spraying and single-account guessing are
bounded.
   - Verify: Attacks are limited whether they vary the username or the source, without one key masking the other
2. Count only failed attempts, add an increasing delay after a few failures, and
temporarily lock the key after a threshold; reset the counter on a successful
login.
   - Verify: Repeated failures slow down and then lock out, while a correct password clears the counter
3. On lockout return `429` with `Retry-After` using the same generic wording for
known and unknown accounts, and log the throttled attempts for monitoring.
   - Verify: The response does not reveal whether the account exists, and lockouts appear in logs/alerts

### Workflow: Sliding Window Redis

```text
Progress:
- [ ] Decide the quota and window (e.g
- [ ] Record each hit in a Redis sorted set keyed by timestamp (or run a Lua script),
drop entries older than the window with `ZREMRANGEBYSCORE`, and count the rest in
one atomic operation
- [ ] If the count exceeds the quota, respond `429 Too Many Requests` with `Retry-After`
set to the seconds until the oldest in-window hit ages out; otherwise proceed
```

1. Decide the quota and window (e.g. 60 requests / 60s) and build a key from the scope
you are bounding, such as `rl:{route}:{userIdOrIp}`.
   - Verify: The key uniquely identifies the client/scope and the window matches the intended policy
2. Record each hit in a Redis sorted set keyed by timestamp (or run a Lua script),
drop entries older than the window with `ZREMRANGEBYSCORE`, and count the rest in
one atomic operation.
   - Verify: Concurrent requests cannot both slip past the limit, and old entries expire
3. If the count exceeds the quota, respond `429 Too Many Requests` with `Retry-After`
set to the seconds until the oldest in-window hit ages out; otherwise proceed.
   - Verify: An over-limit request gets 429 plus a correct Retry-After, and an under-limit request passes

## Best practices

- Decide explicitly what happens when the counter store is unreachable — fail open
(allow traffic) for availability-critical public paths, or fail closed (block) for
sensitive endpoints like login — and log the degraded state
- For login and other credential checks, escalate on repeated failures — increase
the delay or temporarily lock the account/IP after N failed attempts — on top of
a flat request-rate limit
- When a client exceeds the limit, respond `429 Too Many Requests` with a
`Retry-After` header (and optionally `RateLimit-*` headers), never a generic 500
or a silent drop

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Counting in per-process memory behind multiple workers | Each worker keeps its own counter, so the effective limit multiplies by the worker<br>count and is inconsistent behind a load balancer. | Keep counters in a shared store such as Redis so every worker and server sees one<br>authoritative count. |
| Incrementing a counter without an expiry | Without an `EXPIRE`, the window never rolls over, so legitimate clients are locked<br>out permanently and Redis memory grows unbounded. | Set the expiry when the key is first created (e.g. `INCR` then `EXPIRE` only on the<br>first hit, or `SET key 1 EX window NX` then `INCR`) so every window self-cleans. |
| Blocking with a wrong status and no retry hint | Clients cannot distinguish throttling from a crash, retry immediately and worsen<br>the load, and monitoring misreports the limiter as errors. | Return `429 Too Many Requests` with a `Retry-After` header so clients back off<br>correctly and dashboards stay accurate. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Debugging

1. **Keep the limiter check off the critical latency budget** — The limiter runs before the real work on every request, so its cost is pure
overhead; multiple round trips or unbounded sorted-set growth degrade tail latency. Fix: Collapse the check into one atomic round trip (Lua or pipelined `INCR`/`EXPIRE`),
bound the window structure, and reuse a persistent Redis connection.
2. **Fixed window allows a 2x burst at the boundary** — Developers assume "100 per minute" means at most 100 in any 60 seconds, but a
fixed window measures calendar minutes, not a rolling window. Fix: Use a sliding-window counter (or sliding-log/weighted approximation) when boundary
bursts matter, and reserve fixed windows for tolerant, coarse limits.
3. **Non-atomic get-then-set undercounts under load** — The check and the increment are separate operations across the network; without
atomicity the limiter is only approximate exactly when it matters — during a burst. Fix: Use an atomic `INCR` (with `EXPIRE`) or a single Lua script so the increment and
limit check happen as one server-side operation.
4. **Trusting a spoofable client IP as the key** — `X-Forwarded-For` is client-controlled unless a trusted proxy sets it; naively
reading `$_SERVER['HTTP_X_FORWARDED_FOR']` trusts attacker input for the key. Fix: Resolve the real client IP through your trusted-proxy configuration and take only
the hop your infrastructure sets, or key on an authenticated user id where possible.

## Performance notes

- **Keep the limiter check off the critical latency budget** — A limiter that makes several Redis round trips per request, or that runs an
expensive sliding-log cleanup on every call, adds measurable latency to every
request on the hot path.
- **Update Redis counters atomically to stay correct and fast** — Increment and expire the counter in one atomic operation — `INCR` plus `EXPIRE`
in a pipeline/MULTI, or a single Lua script — so concurrent requests cannot
read-modify-write past the limit, and keep the check to one round trip.

## Production checklist

- [ ] Over-limit responses use HTTP 429 with a correct `Retry-After` header, and there is
a test asserting the status and header when the limit is exceeded.
- [ ] Login, password-reset, and token endpoints are rate limited on a combined key
(e.g. IP + username) with progressive backoff or lockout on repeated failures.
- [ ] The behavior when the counter store is unreachable is an explicit, per-endpoint
fail-open or fail-closed decision, and the degraded state is logged and alertable.
- [ ] Counters are held in Redis (or an equivalent shared store), incremented atomically
with a TTL, so all workers and servers enforce one consistent limit.
- [ ] When keying on IP, the real client address is resolved through trusted-proxy
settings rather than a raw client-supplied `X-Forwarded-For`.

## Version notes

- **Framework limiters need PHP 8.0+** (PHP >=7.4) — Symfony's RateLimiter component (with sliding-window and token-bucket policies) and
Laravel's `RateLimiter` facade both run on modern PHP; on PHP 7.4 use a maintained
library or a direct Redis implementation instead.

## Security

- **Rate limiting is a control, not a substitute for auth** — Treat rate limiting as one layer that slows automated abuse; pair it with strong
authentication, MFA, input validation, and authorization — it does not by itself
stop a valid-but-malicious request.
- **Do not leak account state through limiter responses** — Use identical throttling responses and timing for existing and non-existing
accounts so a limiter or lockout message cannot be used to enumerate valid
usernames or emails.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/security/rate-limiting.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/decision-engine.md](references/decision-engine.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/security.md](references/security.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [databases/redis](../../databases/redis/SKILL.md), [laravel/rate-limiting](../../laravel/rate-limiting/SKILL.md), [security/owasp-top-10-php](../../security/owasp-top-10-php/SKILL.md)  

<!-- graph-fragment: graph/fragments/security/rate-limiting.yaml -->

## Skill contract

**Produces:** `ratelimit.security-configured`  
**Requires:** `cache.redis-configured`  
**Risk:** medium · **Confidence:** 0.9

<!-- contract-fragment: contracts/fragments/security/rate-limiting.yaml -->
