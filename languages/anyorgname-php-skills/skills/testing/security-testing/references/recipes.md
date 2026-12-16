---
parent-skill: security-testing
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/testing/security-testing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: PHP Security Testing

## Recipe: Authz Suite

1. In a Pest/PHPUnit feature test, create the owner (or privileged role) and a second
unrelated user, plus the resource the endpoint protects.
   - Verify: Both users and the target resource exist in the test database.
2. Hit the route three ways — as the owner (expect 200), as the other user (expect
403), and with no auth (expect 401) — using the app's HTTP test client.
   - Verify: All three status assertions pass against the current policy.
3. On the 403 case, additionally assert the response body does not contain the
protected record's fields, then wire the test into CI.
   - Verify: Reintroducing the record into the 403 body fails the test in CI.

## Recipe: Injection Suite

1. Define a dataset of attack strings — SQLi (`' OR 1=1 --`), XSS
(`<script>alert(1)</script>`), path traversal (`../../etc/passwd`), and a null byte.
   - Verify: The dataset is bound to the test with a Pest dataset or PHPUnit data provider.
2. For each payload, submit it through the real endpoint and assert the safe effect —
stored/echoed escaped, no extra query rows, no schema-revealing error.
   - Verify: Each dataset row runs as its own case and asserts neutralised output.
3. Add a taint-aware SAST run (e.g. Psalm `--taint-analysis` or PHPStan taint rules) to
CI so any new untrusted-to-sink flow fails even without an explicit payload.
   - Verify: Introducing a raw concatenation into a query is caught by SAST in CI.
