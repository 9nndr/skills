---
parent-skill: mocking
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/testing/mocking/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: PHPUnit Test Doubles and Mocking

## Forgetting Mockery::close skips verification

With Mockery, expectations are only verified when `Mockery::close()` runs; omitting it
in tearDown means unmet expectations never fail the test.

**Why:** A test that should fail on a missing call passes silently, giving false confidence.

**Fix:** Call `Mockery::close()` in `tearDown()` or use the `MockeryPHPUnitIntegration` trait so
verification runs automatically after every test.

## Over-mocking couples tests to implementation

Mocking every collaborator and asserting each internal call makes the test mirror the
implementation, so any refactor breaks it even when behavior is unchanged.

**Why:** These brittle tests raise the cost of change and give false failures that erode trust in the suite.

**Fix:** Mock only true boundaries (I/O, external services); prefer state assertions and real
in-memory collaborators for internal logic.

## Adding expects turns a stub into a fragile mock

Attaching `->expects($this->once())` to a call you only meant to stub silently adds an
interaction assertion, failing the test if the call count changes.

**Why:** The test now fails for reasons unrelated to the behavior it claims to check, confusing readers.

**Fix:** Use `->method(...)->willReturn(...)` (no `expects`) when you only need a return value, and
reserve `expects()` for interactions you deliberately want to verify.
