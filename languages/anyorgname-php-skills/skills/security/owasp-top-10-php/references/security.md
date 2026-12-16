---
parent-skill: owasp-top-10-php
purpose: security
layer: 1
load-when: Agent handles I/O, auth, or untrusted input
---
<!-- generated: do not edit — source: knowledge/atoms/security/owasp-top-10-php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Security: OWASP Top 10 for PHP

## Deny by default and fail closed across categories

Default to denying access, rejecting input, and failing closed on errors — grant
access, accept input, or continue only after an explicit, verified check passes.

**Why:** Insecure design (A04) and misconfiguration (A05) usually stem from permissive
defaults; a deny-by-default posture turns forgotten checks into safe failures
instead of open doors.
