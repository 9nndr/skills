---
parent-skill: rate-limiter
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/rate-limiter/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: Symfony Rate Limiter

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
What throttling behavior does this endpoint need?
├── A cheap approximate per-interval count is good enough: → fixed window — cheapest per-interval counter, not for security limits
├── Need a smooth cap and abuse protection with no boundary burst: → sliding window — a rolling limit that resists boundary bursts
└── Occasional bursts are fine as long as the average holds: → token bucket — allow bursts up to the bucket size, refill at a steady rate
```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | Sliding window policy | Abuse protection or a smooth rolling cap matters, e.g. login or public API. | Deliberate bursts are desirable, or the absolute cheapest counter is required. |
| 2 | Token bucket policy | Clients may legitimately burst as long as the sustained average is bounded. | You need to strictly forbid any burst above the nominal rate. |
| 3 | Fixed window policy | A low-stakes, approximate per-interval count is enough and cost matters most. | The endpoint is security-sensitive and a boundary burst would be harmful. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| A public API must cap requests per client while allowing modest bursts. | Configure a `token_bucket` limiter keyed by API key or user id and expose the<br>remaining count in response headers. | Bursts up to the bucket size succeed and sustained traffic settles at the refill rate. |
| The Redis backing store becomes unreachable at runtime. | Choose fail-closed for security-critical endpoints (deny) and fail-open only where<br>availability outweighs the limit, and monitor either way. | A simulated Redis outage produces the intended deny-or-allow behavior, and alerts fire. |
| A login or token endpoint must resist credential brute force. | Enable firewall `login_throttling` (or a sliding_window limiter) keyed by IP and<br>username, backed by Redis. | Repeated failed logins from one source are blocked after max_attempts. |
| A request exceeds its budget and must be rejected cleanly. | Check `isAccepted()`, return HTTP 429, and set `Retry-After` from<br>`getRetryAfter()`. | The over-limit request receives 429 with a Retry-After header. |
| Limits must hold across many PHP-FPM workers and multiple app servers. | Back the limiter with a Redis cache pool so all processes share one counter. | The remaining budget is identical no matter which worker or server handles a request. |
