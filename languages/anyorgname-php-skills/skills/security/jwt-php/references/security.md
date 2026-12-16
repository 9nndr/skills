---
parent-skill: jwt-php
purpose: security
layer: 1
load-when: Agent handles I/O, auth, or untrusted input
---
<!-- generated: do not edit — source: knowledge/atoms/security/jwt-php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Security: JWT in PHP

## Treat the payload as untrusted until verified

The JWT payload is signed, not encrypted, and is fully attacker-readable and
attacker-supplied until the signature checks out — read claims only from the
verified result and never before verification.

**Why:** Acting on base64-decoded claims before verifying the signature is trusting raw
attacker input, which enables identity spoofing and privilege escalation.
