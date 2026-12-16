---
parent-skill: security-testing
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/testing/security-testing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: PHP Security Testing

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
What is the concern — access control, untrusted input reaching a sink, robustness of
a parser, or whole-app runtime posture?

├── The concern is who may perform an action: → write a feature test hitting the route as each role — assert 200 for the allowed
actor and 401/403 for everyone else, plus no data leak in the denied body.

├── Untrusted input can reach a query, view, or shell: → write a dataset-driven test feeding known SQLi/XSS/traversal payloads and assert
each is parameterised, escaped, or rejected, backed by SAST taint analysis in CI.

├── A parser, decoder, or upload handler must survive hostile input: → add fuzzing or property-based tests that throw random, oversized, and malformed
input and assert no crash, hang, or unintended path — catching DoS and encoding bugs.

└── You need to probe the deployed app's runtime posture: → run a DAST scanner (e.g. OWASP ZAP) against a staging build to catch headers,
misconfig, and reachable endpoints that unit and feature tests never exercise.

```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | Assertion feature tests (Pest/PHPUnit) | The security property is deterministic and expressible as an HTTP or method call<br>with an expected status/body — access control, CSRF rejection, rate-limit 429s. | The concern is emergent runtime configuration or requires exploring unknown inputs,<br>where a scanner or fuzzer fits better. |
| 2 | SAST taint analysis | You want to prove untrusted data cannot reach a dangerous sink across the whole<br>source without enumerating every payload by hand. | The property depends on runtime state or third-party services SAST cannot see, or<br>the code is dynamic enough that taint tracking is noisy. |
| 3 | DAST dynamic scan | You need to probe the running app for missing headers, misconfiguration, and<br>reachable endpoints that source-level tests cannot observe. | You have no deployable staging target, or you need precise, fast feedback on a<br>single unit of code where a feature test is cheaper. |
| 4 | Fuzzing / property-based tests | The unit parses or decodes untrusted bytes and you cannot enumerate every malformed<br>case, so you want generated input to hunt crashes and DoS. | The input space is small and fully enumerable, where explicit dataset cases give<br>clearer, faster, reproducible coverage. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| The suite only checks that a request "fails", so an authentication regression (401)<br>and an authorization regression (403) look identical. | Split into two tests — an unauthenticated request must be 401, and an authenticated<br>but unauthorized request must be 403. | Removing auth flips the first to 401 and removing a policy flips the second to 403. |
| A forbidden request returns 403 yet the JSON body still contains the protected<br>record, so a status-only test passes while data leaks. | Assert both the 403 status and that the body omits the sensitive fields, using a<br>second actor who must not see the resource. | The test fails if the body regains the protected fields even when the status stays 403. |
| CSRF middleware is globally disabled in the test environment, so no test ever<br>exercises token rejection and a broken guard ships green. | Add at least one test that keeps CSRF enabled and asserts a tokenless state-changing<br>request is rejected, rather than disabling the middleware everywhere. | The dedicated CSRF test fails if the middleware is removed from the route. |
| An injection test sends a payload and asserts a 200, so it passes even if the app<br>executed the injection, because success was never the risk. | Assert the observable safe outcome — the malicious string is stored/echoed escaped,<br>the query returns no extra rows, and no error reveals the schema. | Introducing a raw concatenation makes the test fail on the escaped-output assertion. |
| A 429 rate-limit test intermittently fails because it depends on wall-clock time or<br>a shared limiter store bleeding between tests. | Reset the limiter in a beforeEach hook, freeze or inject the clock, and loop the<br>request a deterministic number of times before asserting the 429 and Retry-After. | The test yields the same 429 assertion on repeated and parallel runs. |
