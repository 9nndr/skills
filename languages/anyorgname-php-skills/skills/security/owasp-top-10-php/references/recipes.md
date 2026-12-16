---
parent-skill: owasp-top-10-php
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/security/owasp-top-10-php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: OWASP Top 10 for PHP

## Recipe: Harden Php Config

1. Set `display_errors=Off` and `log_errors=On` in production, disable dangerous
functions you do not need, and remove sample/default files from the web root.
   - Verify: An induced error shows a generic page while details appear only in server logs
2. Add a Content-Security-Policy, HSTS, and `X-Content-Type-Options: nosniff`, and set
session cookies `Secure`, `HttpOnly`, and `SameSite`.
   - Verify: Response headers include the policies and cookies carry the secure flags
3. Run `composer audit` in CI to catch vulnerable packages, commit `composer.lock`,
and log auth and access-control failures to a monitored store with secrets redacted.
   - Verify: CI fails on a known-vulnerable dependency and a failed login appears in the logs

## Recipe: Owasp Review Pass

1. List every route, form, API, file upload, and outbound request, and mark where
untrusted input crosses into the app — this is the attack surface to review.
   - Verify: Each entry point has an owner and a note of what input it accepts
2. For each entry point, check access control (A01), crypto (A02), injection (A03),
design (A04), config (A05), components (A06), auth (A07), integrity (A08), logging
(A09), and SSRF (A10), recording findings with their category.
   - Verify: Every entry point has a pass/fail note against all ten categories
3. Rank findings by exploitability and impact, fix broken access control and
injection first, and hand each finding to the focused skill (e.g. SQL injection or
JWT) for the concrete remediation.
   - Verify: Each finding has a severity, an owner, and a linked remediation task
