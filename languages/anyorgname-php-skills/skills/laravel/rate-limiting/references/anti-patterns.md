---
parent-skill: rate-limiting
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/rate-limiting/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Laravel Rate Limiting

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| One global limit for auth and public endpoints alike | A loose global limit lets credential-stuffing and brute-force attacks run at nearly full speed against auth endpoints. | Give sensitive endpoints their own strict limiter keyed by identifier, separate from the general API limit. |
| Scattering throttle:60,1 literals across routes | Duplicated literals drift apart, hide the real policy, and make per-plan limits impossible to reason about. | Define one named limiter with RateLimiter::for and apply throttle:name so the policy lives in a single place. |
| Hand-rolling rate limits with sleeps or DB counters | Home-grown throttles race under concurrency, block worker or request threads on<br>sleep, and miss the Retry-After and 429 handling Laravel provides. | Use `RateLimiter::attempt`/`tooManyAttempts` or the throttle middleware backed by<br>Redis so the counter is atomic and the 429 response is correct. |
