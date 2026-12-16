---
parent-skill: rate-limiting
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/security/rate-limiting/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Rate Limiting in PHP

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Counting in per-process memory behind multiple workers | Each worker keeps its own counter, so the effective limit multiplies by the worker<br>count and is inconsistent behind a load balancer. | Keep counters in a shared store such as Redis so every worker and server sees one<br>authoritative count. |
| Incrementing a counter without an expiry | Without an `EXPIRE`, the window never rolls over, so legitimate clients are locked<br>out permanently and Redis memory grows unbounded. | Set the expiry when the key is first created (e.g. `INCR` then `EXPIRE` only on the<br>first hit, or `SET key 1 EX window NX` then `INCR`) so every window self-cleans. |
| Blocking with a wrong status and no retry hint | Clients cannot distinguish throttling from a crash, retry immediately and worsen<br>the load, and monitoring misreports the limiter as errors. | Return `429 Too Many Requests` with a `Retry-After` header so clients back off<br>correctly and dashboards stay accurate. |
