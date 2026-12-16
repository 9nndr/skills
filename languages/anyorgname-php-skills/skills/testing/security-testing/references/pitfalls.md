---
parent-skill: security-testing
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/testing/security-testing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: PHP Security Testing

## Protections disabled globally in the test env

CSRF, rate limiting, or auth middleware is turned off across the whole test
environment for convenience, so nothing verifies those guards.

**Why:** Disabling a protection to make ordinary feature tests simpler means a regression in
that protection produces no failing test anywhere.

**Fix:** Keep protections enabled and, where they get in the way, bypass them per-test via an
explicit helper while retaining dedicated tests that exercise them.

## Only the authorized path is tested

A control is covered by a test that logs in as the allowed user and asserts 200, but
there is no test for the disallowed user, so a broken policy passes CI.

**Why:** The deny branch is the security-relevant one; without it, removing a policy check or
a middleware goes unnoticed until it is exploited in production.

**Fix:** For every positive access test add a negative one that asserts 401/403 for an actor
who must not have access.

## Injection test asserts status, not effect

An injection test sends a payload and asserts the request succeeded, so it stays
green even when the injection actually executed.

**Why:** For most injection classes a 200 is expected either way; the security property is
whether the payload was neutralised, not whether the request completed.

**Fix:** Assert the safe effect — the value is stored/rendered escaped, the query returns no
extra rows, and no error discloses the schema.
