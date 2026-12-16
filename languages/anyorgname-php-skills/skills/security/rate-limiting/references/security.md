---
parent-skill: rate-limiting
purpose: security
layer: 1
load-when: Agent handles I/O, auth, or untrusted input
---
<!-- generated: do not edit — source: knowledge/atoms/security/rate-limiting/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Security: Rate Limiting in PHP

## Do not leak account state through limiter responses

Use identical throttling responses and timing for existing and non-existing
accounts so a limiter or lockout message cannot be used to enumerate valid
usernames or emails.

**Why:** Different lockout thresholds or messages per account state turn the rate limiter
into an oracle that confirms which accounts exist.
