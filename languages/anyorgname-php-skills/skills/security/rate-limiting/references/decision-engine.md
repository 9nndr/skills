---
parent-skill: rate-limiting
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/security/rate-limiting/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: Rate Limiting in PHP

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
Do you need accurate rolling limits, controlled bursts, coarse cheap caps, or just edge protection?
├── You only need a crude global volumetric cap: → Apply a coarse limit at the CDN, load balancer, or web server instead of in the app.
├── A small boundary spike is acceptable and simplicity matters: → Use a fixed-window counter (single INCR + EXPIRE), accepting a 2x edge burst.
├── You need an accurate limit with no boundary burst: → Use a sliding-window counter backed by an atomic Redis operation.
└── You want to allow short bursts up to a capacity: → Use a token-bucket limiter with a refill rate and a burst capacity.
```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | Sliding-window counter | You need an accurate limit over any rolling window and cannot tolerate a burst at<br>the window boundary — the safest default for security limits. | Memory or per-request cost of tracking timestamps outweighs the accuracy, and a<br>coarse cap is enough. |
| 2 | Token-bucket limiter | You want a steady average rate but allow short, bounded bursts up to a capacity —<br>good for APIs that get bursty legitimate traffic. | Any burst above the average is unacceptable, in which case a sliding window is<br>stricter. |
| 3 | Fixed-window counter | You want the simplest, cheapest limiter (one INCR + EXPIRE) and a 2x burst at the<br>window boundary is acceptable. | The endpoint is security-sensitive and the boundary burst would let an attacker<br>double the effective rate. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| The limit must hold over any rolling window with no edge burst | Use a sliding-window counter (sorted set or Lua) updated atomically in Redis. | Sending the quota at a window boundary and again just after does not exceed the<br>rolling limit. |
| Legitimate traffic is bursty and short bursts up to a capacity are fine | Use a token-bucket limiter with a refill rate and a burst capacity stored in Redis. | A burst up to capacity passes, then the rate settles to the refill rate. |
| The counter shows the client is over the configured limit | Respond `429 Too Many Requests` with a `Retry-After` header and stop processing the<br>request. | The response status is 429 and `Retry-After` matches the time until the window<br>frees up. |
| The endpoint authenticates credentials and faces brute-force or stuffing | Rate limit on a combined IP + username key, count only failures, and add<br>progressive backoff or lockout on repeated failures. | Repeated wrong passwords slow and lock out, and a correct login resets the counter. |
| Redis or the shared counter store is down when a request arrives | Apply the endpoint's pre-decided mode — fail open for availability-critical public<br>routes, fail closed for sensitive routes — and log the degraded state. | Behavior matches the documented mode for that endpoint and an alert fires on the<br>outage. |
