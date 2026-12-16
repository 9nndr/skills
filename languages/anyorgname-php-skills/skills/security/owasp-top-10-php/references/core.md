---
parent-skill: owasp-top-10-php
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/security/owasp-top-10-php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: OWASP Top 10 for PHP

## A05 — Disable debug output and lock down configuration

For A05 Security Misconfiguration, set `display_errors=Off` in production, log
errors instead of showing them, remove default/sample files and unused features,
and send security headers (CSP, HSTS, X-Content-Type-Options).

**Why:** Verbose errors leak stack traces and paths, and default configs ship insecure;
disabling debug output and adding headers closes easy reconnaissance and attack
vectors.

## A06 — Track and patch vulnerable Composer dependencies

For A06 Vulnerable and Outdated Components, keep dependencies current, run
`composer audit` in CI, remove unused packages, and pin versions with a committed
`composer.lock`.

**Why:** Most PHP apps inherit far more third-party code than they write; an unpatched
dependency is a public, exploitable entry point, and `composer audit` surfaces
known CVEs automatically.

## A10 — Allow-list outbound URL targets to stop SSRF

For A10 Server-Side Request Forgery, when fetching a user-supplied URL validate the
scheme and host against an allow-list, resolve and reject private/loopback/metadata
IP ranges, and disable redirects that could escape the allow-list.

**Why:** SSRF lets an attacker make the server reach internal services or cloud metadata
endpoints; validating the resolved destination — not just the string — is what
actually blocks it.
