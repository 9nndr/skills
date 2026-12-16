---
name: mocking
description: >-
  Isolate the unit under test with test doubles on PHP 8.1+ — stubs versus mocks, createMock and
  createStub, expectation verification, and Mockery/Prophecy. Use when the user wants to test a
  class in isolation by replacing a collaborator (repository, gateway, clock) with a test double on
  PHP 8.1+; the user wants a dependency to return a fixed value (or throw) so the unit under test
  has predictable inputs on PHP 8.1+; the user wants to assert that a method was called on a
  dependency a certain number of times or with certain arguments on PHP 8.1+. Keywords: mocking,
  testing, test-doubles, stubs, php81.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '1'
  pack: testing
  status: stable
  maturity: stable
  trust:
    score: 1
    label: production-ready
    policy: activate-freely
  lifecycle: active
  review-by: '2027-06-01'
  php: '>=8.1'
  php-max: '8.4'
  tags:
    - mocking
    - testing
    - test-doubles
    - stubs
    - php81
    - integration
    - pure-logic
    - expectations
    - design
    - value-objects
    - mocks
    - mockery
  requires:
    - testing/phpunit-basics
  related:
    - testing/pest-basics
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/testing/mocking/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# PHPUnit Test Doubles and Mocking

## When to use

- The user wants to test a class in isolation by replacing a collaborator (repository, gateway, clock) with a test double on PHP 8.1+.
- The user wants a dependency to return a fixed value (or throw) so the unit under test has predictable inputs on PHP 8.1+.
- The user wants to assert that a method was called on a dependency a certain number of times or with certain arguments on PHP 8.1+.

## When NOT to use

- Do not use this skill when the goal is an integration test that must exercise the real database, HTTP client, or filesystem.
- Do not use this skill when the unit under test is pure logic with no dependencies to replace.

## Core guidance

- **Double against interfaces, not concretes** — Create test doubles from the interface (or an abstraction) the unit depends on rather
than from a concrete implementation class.
- **Stub for state, mock for behavior** — Use a stub (`createStub()`) when you only need canned return values, and a mock
(`createMock()` with `expects()`) when the test must verify that a call happened.

## Quick recipe

1. In the test, call `$repo = $this->createMock(OrderRepository::class)` (or `createStub`
for a pure stub) against the collaborator's interface. (verify: The double is an instance of the interface and can be injected into the subject)
2. Configure canned returns with `->method('find')->willReturn($order)` and, only for calls
you must verify, add `->expects($this->once())` with `->with(...)`. (verify: Stubbed calls return the fixture; verified calls carry an explicit invocation matcher)
3. Inject the double into the subject, run the behavior, assert on the resulting state, and
let PHPUnit verify any mock expectations automatically at teardown. (verify: The test passes when the interaction and state match, and fails if either drifts)

## Best practices

- State how often a mocked method should be called with the invocation matchers
(`->expects($this->once())`, `->never()`, `->exactly(2)`) and constrain arguments with `->with(...)`
- Prefer PHPUnit's built-in doubles by default; adopt Mockery (fluent, allows partials)
or Prophecy (promise-based) when you need their expressiveness on a specific double
- Program a double's responses with `->willReturn(...)`, `->willReturnMap(...)`, or
`->willThrowException(...)` on the stubbed method rather than subclassing

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Asserting every incidental interaction | Over-specifying interactions makes tests fail on harmless changes and buries the one interaction that matters. | Verify only the interactions central to the behavior; stub the rest without expectations. |
| Partially mocking the class under test | Replacing part of the subject means you are no longer testing the real code path, so the test proves nothing. | Extract the mocked responsibility into a collaborator and inject a double for it, keeping<br>the class under test fully real. |
| Mocking a value object or entity | Mocking a simple data holder adds indirection and can diverge from the real object's behavior, hiding bugs. | Construct the real value object with test data; reserve doubles for collaborators with behavior or I/O. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **Forgetting Mockery::close skips verification** — With Mockery, expectations are only verified when `Mockery::close()` runs; omitting it
in tearDown means unmet expectations never fail the test. Fix: Call `Mockery::close()` in `tearDown()` or use the `MockeryPHPUnitIntegration` trait so
verification runs automatically after every test.
2. **Over-mocking couples tests to implementation** — Mocking every collaborator and asserting each internal call makes the test mirror the
implementation, so any refactor breaks it even when behavior is unchanged. Fix: Mock only true boundaries (I/O, external services); prefer state assertions and real
in-memory collaborators for internal logic.
3. **Adding expects turns a stub into a fragile mock** — Attaching `->expects($this->once())` to a call you only meant to stub silently adds an
interaction assertion, failing the test if the call count changes. Fix: Use `->method(...)->willReturn(...)` (no `expects`) when you only need a return value, and
reserve `expects()` for interactions you deliberately want to verify.

## Version notes

- **Prophecy unbundled from PHPUnit 10** (PHP >=8.1) — From PHPUnit 10 (PHP 8.1+) Prophecy is no longer bundled; install
`phpspec/prophecy-phpunit` explicitly, or use the built-in mock builder or Mockery.

## Security

- Not applicable — no I/O, auth, or untrusted input.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/testing/mocking.yaml`.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Prerequisites:** [testing/phpunit-basics](../../testing/phpunit-basics/SKILL.md)  
**Related:** [testing/pest-basics](../../testing/pest-basics/SKILL.md)  

<!-- graph-fragment: graph/fragments/testing/mocking.yaml -->
