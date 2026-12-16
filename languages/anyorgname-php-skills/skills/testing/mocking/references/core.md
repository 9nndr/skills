---
parent-skill: mocking
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/testing/mocking/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: PHPUnit Test Doubles and Mocking

## Express call expectations with matchers

State how often a mocked method should be called with the invocation matchers
(`->expects($this->once())`, `->never()`, `->exactly(2)`) and constrain arguments with `->with(...)`.

**Why:** Explicit matchers let PHPUnit verify the interaction automatically at teardown, so the
test fails if the collaborator is called the wrong number of times or with wrong arguments.

## Reach for Mockery or Prophecy for richer doubles

Prefer PHPUnit's built-in doubles by default; adopt Mockery (fluent, allows partials)
or Prophecy (promise-based) when you need their expressiveness on a specific double.

**Why:** The built-in mock builder covers most cases with zero extra dependencies; third-party
libraries add power (partial mocks, spies) but also a dependency and a second syntax to learn.

## Configure return values with willReturn

Program a double's responses with `->willReturn(...)`, `->willReturnMap(...)`, or
`->willThrowException(...)` on the stubbed method rather than subclassing.

**Why:** These configurators cover fixed values, argument-dependent values, and error paths
without hand-writing a fake class, keeping the test focused on the scenario.
