---
parent-skill: strategy-test-driven
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-test-driven/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Strategy — Test-Driven Changes

## Over-mocking couples tests to internals

Asserting on every internal call and mocking collaborators heavily ties the test
to the current implementation rather than the behavior.

**Why:** Such tests break on harmless refactors and pass even when the real behavior is
wrong, so they cost maintenance without protecting the contract.

**Fix:** Test through the public interface with real collaborators where practical, and
mock only true external boundaries.

## A test that was never seen to fail

Writing the test after the implementation and never watching it fail can hide a
test that passes even when the behavior is broken.

**Why:** A test that has only ever been green may be asserting the wrong thing or not
running at all, so it gives false confidence.

**Fix:** Temporarily break the implementation or write the test first and confirm it goes
red for the intended reason before making it green.

## Running only the new test, not the suite

Running only the one test you just wrote can leave a regression elsewhere
undetected until much later.

**Why:** A change that satisfies the new test can still break neighbors; a partial run
gives a green that does not reflect the real state of the suite.

**Fix:** Run the full relevant suite before declaring the change done, and treat any red
test as blocking.
