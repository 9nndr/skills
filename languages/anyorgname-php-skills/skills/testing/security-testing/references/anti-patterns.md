---
parent-skill: security-testing
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/testing/security-testing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: PHP Security Testing

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Testing your code but ignoring vulnerable dependencies | A large share of real breaches come through vulnerable third-party packages, which<br>your own assertion tests will never surface. | Run a dependency audit (e.g. `composer audit`) in CI and fail on known-vulnerable<br>packages alongside your security test suite. |
| Using real credentials or PII in security tests | Test code is widely readable and often logged; real secrets in fixtures leak into<br>repos, CI logs, and screenshots, creating the very exposure you are testing against. | Generate disposable fixtures and fake credentials, and load any needed test secrets<br>from an isolated, non-production secret store. |
| Treating a scanner as the whole strategy | Generic scanners miss application-specific authorization and business-logic flaws<br>because they do not know your roles, ownership, or intended behavior. | Pair scanners with hand-written authz, injection, and abuse tests that encode your<br>domain's specific security rules. |
