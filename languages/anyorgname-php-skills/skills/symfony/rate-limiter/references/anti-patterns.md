---
parent-skill: rate-limiter
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/rate-limiter/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Symfony Rate Limiter

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Using fixed window for brute-force protection | A fixed window resets abruptly at the boundary, so an attacker can send a full burst<br>just before the reset and another right after, doubling the effective rate. | Use `sliding_window` (or a token bucket) for abuse protection so the boundary burst<br>is smoothed and the real rate stays capped. |
| Keying the limiter by a client-controlled header | An attacker just changes the header value on each request to get a fresh budget,<br>making the limit meaningless. | Key by a trusted identity — the real client IP resolved through configured trusted<br>proxies, or the authenticated user id — not an unvalidated header. |
| Ignoring the accept result of consume | Consuming without acting on the result means the limiter tracks usage but never<br>actually blocks anyone, so the endpoint is unprotected despite looking limited. | Check `isAccepted()` (or call `ensureAccepted()`) on every consume and return 429<br>when the request is over budget. |
