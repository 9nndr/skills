---
parent-skill: owasp-top-10-php
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/security/owasp-top-10-php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: OWASP Top 10 for PHP

## Enforcing access control only in the UI

Hiding a button or omitting a menu link is not access control; the underlying
route or API still executes if called directly, so the check must run server-side.

**Why:** Developers equate "the user cannot see it" with "the user cannot do it", but an
attacker crafts the request directly — the classic A01 broken access control.

**Fix:** Enforce the authorization check in the controller/middleware for every protected
action and object, and add a test that a forbidden request returns 403.

## Validating an SSRF URL by string prefix only

Checking that a user URL merely "starts with https://example.com" is bypassable
via redirects, `@`-userinfo tricks, DNS rebinding, or hosts that resolve to
internal IPs.

**Why:** String checks validate the text, not the destination the server actually connects
to, so the request can still reach internal services — an A10 SSRF.

**Fix:** Parse the URL, allow-list the scheme and host, resolve the IP and reject
private/loopback/link-local/metadata ranges, and disable following redirects.

## Leaving display_errors on in production

Shipping with `display_errors=On` exposes stack traces, file paths, SQL, and
library versions to attackers on any error page.

**Why:** A development setting carried into production turns every error into free
reconnaissance — an A05 security misconfiguration.

**Fix:** Set `display_errors=Off` and `log_errors=On` in production, return a generic error
page, and route details to server-side logs only.
