---
parent-skill: rate-limiting
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/security/rate-limiting/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Rate Limiting in PHP

## Recipe: Login Brute Force Defense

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

## Recipe: Sliding Window Redis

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
