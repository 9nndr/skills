---
name: ci-cd-engineering
description: "Develop or repair firmware CI pipelines, build matrices, artifact provenance, test gates, and hardware-runner scheduling. Use release management for artifact acceptance, distribution and rollback decisions."
---

# CI/CD Engineering

## Establish runner and artifact boundaries

Get existing pipeline, CI platform and runner types, normal build/test entrypoints, board/feature matrix, hardware capacity, artifact retention policy and required gates. Identify trust boundaries for untrusted contributions, secrets, signing and field distribution.

## Make failures attributable

1. Separate source validation, build, host tests, physical tests and packaging with explicit inputs and outputs. Pin toolchains and record source identity, resolved dependencies, configuration and output hashes. Distinguish reproducible build claims from artifact traceability.
2. Scope cache keys to target, compiler, dependency set and relevant options. Demonstrate cold builds and cache invalidation. Have hardware tests consume the exact CI-produced image and record board/fixture identity with results.
3. Grant runner and token permissions per job. Keep secret-dependent stages off untrusted jobs. Use exclusive access per physical device, predictable reset/unlock paths and timeouts. Preserve failure evidence while avoiding credential or proprietary data in artifacts.
4. Set required gates and define behavior for unavailable lab runners, flaky cases and interrupted jobs. Keep retries and quarantined failures visible. Separate pipeline changes from real production signing or deployment authorization.

## Verify and deliver

For two target jobs overwriting a shared image, give outputs target-specific identities and assert the artifact identity at the test boundary. Exercise matrix entries, failure propagation and isolated cache behavior. Return the pipeline change, matrix/gate definitions, evidence and achieved L0–L5 levels.
