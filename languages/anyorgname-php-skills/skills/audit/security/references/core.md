---
parent-skill: security
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/audit/security/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Security Audit

## Verify CSRF tokens and auth on state changes

For every state-changing route (POST/PUT/DELETE), confirm a CSRF token check and an
authorization gate; a missing token or an unguarded mutating endpoint is a finding
citing the route definition and handler.

**Why:** CSRF and broken access control are top OWASP risks that only show up by auditing routes against their guards.
