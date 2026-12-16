---
parent-skill: security-testing
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/testing/security-testing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: PHP Security Testing

## Test CSRF rejection and rate-limit 429s explicitly

Add tests that a state-changing request without a valid CSRF token or nonce is
rejected, and that exceeding the rate limit returns 429 with a Retry-After.

**Why:** CSRF and rate-limiting are easy to disable accidentally during refactors; explicit
tests turn those protections into an enforced contract.

## Fuzz parsers and boundaries with generated input

For parsers, decoders, and upload handlers, add basic fuzzing or property-based
tests that throw random, oversized, and malformed input and assert the code never
crashes, hangs, or executes unintended paths.

**Why:** Hand-written cases miss edge inputs; generated input surfaces buffer, encoding, and
denial-of-service bugs that fixed fixtures never reach.

## Layer SAST and DAST alongside the test suite

Run static analysis security tools (SAST such as Psalm/PHPStan taint analysis) on
every push and schedule dynamic scans (DAST such as OWASP ZAP) against a staging
build, treating both as gates beside your Pest/PHPUnit security tests.

**Why:** SAST finds tainted data flows in source and DAST probes the running app; combined
with assertion tests they cover code, flow, and runtime layers.
