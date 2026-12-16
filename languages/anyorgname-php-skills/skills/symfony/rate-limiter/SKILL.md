---
name: rate-limiter
description: >-
  Throttle requests with the Symfony RateLimiter component — token bucket, sliding window, and fixed
  window policies, cache or Redis storage, and login throttling for abuse protection. Use when the
  user wants to protect a login or API endpoint from brute force by rate limiting requests per IP or
  per user in Symfony; the user must configure the storage backend for Symfony rate-limiter state,
  such as a cache pool or Redis, so limits are shared across processes; the user needs to throttle
  requests or actions with the Symfony RateLimiter component using a token bucket, sliding window,
  or fixed window policy. Keywords: rate-limiter, symfony, throttling, redis, cache, performance,
  security, api.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '2'
  pack: symfony
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=8.1'
  framework: symfony
  framework-min: '6.4'
  framework-max: 7.x
  tags:
    - rate-limiter
    - symfony
    - throttling
    - redis
    - cache
    - performance
    - security
    - api
    - infrastructure
    - framework
    - policy
    - http
  requires:
    - databases/redis
  related:
    - symfony/routing
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
  contract:
    contractVersion: 1
    inputs: 1
    outputs: 1
    confidence: 0.85
    risk: medium
    produces:
      - ratelimit.configured
    requires:
      - cache.redis-configured
---

<!-- generated: do not edit — source: knowledge/atoms/symfony/rate-limiter/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Symfony Rate Limiter

## When to use

- The user wants to protect a login or API endpoint from brute force by rate limiting requests per IP or per user in Symfony.
- The user must configure the storage backend for Symfony rate-limiter state, such as a cache pool or Redis, so limits are shared across processes.
- The user needs to throttle requests or actions with the Symfony RateLimiter component using a token bucket, sliding window, or fixed window policy.

## When NOT to use

- Do not use the application RateLimiter for coarse, network-level limits that a reverse proxy, API gateway, or WAF should enforce before PHP boots.
- Do not use this skill for rate limiting outside the Symfony RateLimiter component, such as Laravel throttle middleware or a raw Redis script.

## Core guidance

- **Match the limiter policy to the traffic shape** — Use `token_bucket` when short bursts are acceptable, `sliding_window` when you want a
smooth rolling cap without edge spikes, and `fixed_window` only when a cheap,
approximate per-interval count is enough.

## Decision Engine

> Walk this section before choosing an implementation path.

```text
What throttling behavior does this endpoint need?
├── A cheap approximate per-interval count is good enough: → fixed window — cheapest per-interval counter, not for security limits
├── Need a smooth cap and abuse protection with no boundary burst: → sliding window — a rolling limit that resists boundary bursts
└── Occasional bursts are fine as long as the average holds: → token bucket — allow bursts up to the bucket size, refill at a steady rate
```

**Full engine:** [references/decision-engine.md](references/decision-engine.md) — Decision Tree, Priority Matrix, Decision Table.

## Workflows

### Workflow: Throttle An Endpoint

```text
Progress:
- [ ] Under `framework.rate_limiter`, declare a named limiter with `policy: sliding_window`,
a `limit`, an `interval`, and a `cache_pool` backed by Redis
- [ ] Inject the generated `RateLimiterFactory`, create a limiter keyed by the client
identity, call `consume()`, and throw or return 429 when `isAccepted()` is false
- [ ] Set `X-RateLimit-Remaining` and `Retry-After` from the returned `RateLimit`, then
drive load from several workers to confirm the shared Redis store enforces one global
budget
```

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

### Workflow: Protect Login

```text
Progress:
- [ ] Add `login_throttling` to the firewall with a `max_attempts` and `interval`, which
wires the built-in login rate limiter keyed by IP and username
- [ ] Point the login throttling limiter at a Redis-backed cache pool so failed-attempt
counts are shared across every app server, not isolated per node
- [ ] Drive repeated failed logins to confirm the account is locked with a clear error
after `max_attempts`, then verify a successful login (or interval expiry) resets the
counter
```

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

## Best practices

- Create each limiter with `->create($key)` using a stable identity — client IP,
authenticated user id, or both — and avoid keys an attacker can rotate freely, such
as a spoofable header alone
- Call `consume()` a single time per request on the hot path and reuse the returned
`RateLimit`, since every consume is a network round-trip to the shared store; use a
local cache adapter in front of Redis only if the policy tolerates slight drift
- Back the limiter with a shared store such as Redis (via a cache pool) so every
worker and server counts against the same budget; never use an in-process or
per-node store for a limit that must hold cluster-wide
- When `consume()` reports the limit is not accepted, return HTTP 429 and set a
`Retry-After` header from the limit's `getRetryAfter()`, rather than silently
dropping or delaying the request

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Using fixed window for brute-force protection | A fixed window resets abruptly at the boundary, so an attacker can send a full burst<br>just before the reset and another right after, doubling the effective rate. | Use `sliding_window` (or a token bucket) for abuse protection so the boundary burst<br>is smoothed and the real rate stays capped. |
| Keying the limiter by a client-controlled header | An attacker just changes the header value on each request to get a fresh budget,<br>making the limit meaningless. | Key by a trusted identity — the real client IP resolved through configured trusted<br>proxies, or the authenticated user id — not an unvalidated header. |
| Ignoring the accept result of consume | Consuming without acting on the result means the limiter tracks usage but never<br>actually blocks anyone, so the endpoint is unprotected despite looking limited. | Check `isAccepted()` (or call `ensureAccepted()`) on every consume and return 429<br>when the request is over budget. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Debugging

1. **Consuming tokens more than once per request** — Every `consume()` decrements the counter and hits the store, so duplicate consumes
both waste a round-trip and understate the real allowance. Fix: Consume exactly once per request, cache the returned `RateLimit`, and reuse it for
the headers instead of consuming again.
2. **Limit multiplied by the worker count** — The counter must be shared for the cap to be global; a per-process store isolates
counts to each worker and the aggregate limit balloons. Fix: Configure the limiter's storage to a shared Redis-backed cache pool so all workers
and servers decrement the same budget.
3. **Redis outage silently disables throttling** — The limiter depends on the store to read and write counts; when the store is down the
default behavior may not match the fail mode you actually want. Fix: Choose the fail mode deliberately — fail closed for security-critical endpoints —
and add monitoring so a store outage is visible rather than a silent bypass.

## Performance notes

- **Consuming tokens more than once per request** — Calling `consume()` in both a listener and the controller, or in a retry loop,
double-charges the budget and rejects clients far earlier than the configured limit.
- **Consume once per request to keep the store hot path cheap** — Call `consume()` a single time per request on the hot path and reuse the returned
`RateLimit`, since every consume is a network round-trip to the shared store; use a
local cache adapter in front of Redis only if the policy tolerates slight drift.

## Production checklist

- [ ] Verify a rejected request returns HTTP 429 and a `Retry-After` header derived from
the limit, not a 200 or an unhandled exception.
- [ ] Decide and test what happens when Redis is unreachable — fail open or fail closed —
so an outage does not silently disable throttling on a security-critical endpoint.
- [ ] Ensure each limiter is keyed by a stable identity (IP, user id) that an attacker
cannot trivially rotate to reset their budget.
- [ ] Check that each limiter's `policy`, `limit`, and `rate`/`interval` reflect the
endpoint's real traffic shape and abuse model, not copied defaults.
- [ ] Confirm each limiter's storage is a shared backend (Redis or a shared cache pool),
not APCu or a per-process store, so limits hold across all workers.

## Version notes

- **RateLimiter and login throttling on Symfony 6.4 LTS** (PHP >=8.1) — Symfony 6.4 (LTS) ships the RateLimiter component with `token_bucket`,
`sliding_window`, and `fixed_window` policies configurable under
`framework.rate_limiter`, plus firewall `login_throttling` that builds on it.
- **Compound and no-limit policies in recent Symfony 7.x** (PHP >=8.1) — Recent Symfony 7.x releases let you compose several limiters into one `compound`
limiter and offer a `no_limit` policy for feature-flagging throttling off without
removing the wiring.

## Security

- **Treat the limiter as a security control, not just tuning** — When a limiter guards a login, token, password-reset, or other abuse-prone endpoint,
key it by a trusted identity, use sliding_window, back it with shared Redis, and fail
closed so an outage cannot silently disable protection.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/symfony/rate-limiter.yaml`.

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
**Related:** [symfony/routing](../../symfony/routing/SKILL.md)  

<!-- graph-fragment: graph/fragments/symfony/rate-limiter.yaml -->

## Skill contract

**Produces:** `ratelimit.configured`  
**Requires:** `cache.redis-configured`  
**Risk:** medium · **Confidence:** 0.85

<!-- contract-fragment: contracts/fragments/symfony/rate-limiter.yaml -->
