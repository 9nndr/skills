---
name: phpunit-basics
description: >-
  Write PHPUnit tests on PHP 8.1+ — extending TestCase, assertions, data providers, setUp/tearDown
  fixtures, and attribute-based test metadata. Use when the user wants a PHPUnit test to assert code
  throws an exception using expectException on PHP 8.1+; the user wants to run the same PHPUnit test
  body over multiple input rows via a data provider on PHP 8.1+; the user wants to build a fresh
  fixture before each PHPUnit test and tear it down afterward on PHP 8.1+; the user wants to write a
  test that extends `TestCase` and asserts behavior with PHPUnit on PHP 8.1+. Keywords: phpunit,
  testing, php81, assertions, data-providers.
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
    - phpunit
    - testing
    - php81
    - assertions
    - data-providers
    - e2e
    - pest
    - data-provider
    - structure
    - isolation
    - setup
    - testcase
  related:
    - testing/pest-basics
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/testing/phpunit-basics/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# PHPUnit Testing Basics

## When to use

- The user wants a PHPUnit test to assert code throws an exception using expectException on PHP 8.1+.
- The user wants to run the same PHPUnit test body over multiple input rows via a data provider on PHP 8.1+.
- The user wants to build a fresh fixture before each PHPUnit test and tear it down afterward on PHP 8.1+.
- The user wants to write a test that extends `TestCase` and asserts behavior with PHPUnit on PHP 8.1+.

## When NOT to use

- Do not use this skill for browser-driven or end-to-end UI testing that needs a headless browser harness.
- Do not use this skill when the project has standardized on Pest's function-style tests and expectation API.

## Core guidance

- **Prefer assertSame for scalars and identity** — Assert scalars and same-instance expectations with `assertSame()` (strict `===`) and
reserve `assertEquals()` (loose `==`) for structural value equality.
- **Declare data providers as static methods** — Bind a provider with the `#[DataProvider('cases')]` attribute and declare the provider
as a `public static function` returning rows of arguments.
- **Build fixtures in setUp, not the constructor** — Create per-test state in `setUp(): void` (and release it in `tearDown()`), assigning to
instance properties, rather than in the test-class constructor.

## Quick recipe

1. Create a `final class XTest extends TestCase`, and build the subject under test in a
`setUp(): void` method assigned to a typed property. (verify: The class autoloads under the test namespace and setUp runs without error)
2. Add a `#[Test]`-attributed method that arranges inputs, acts on the subject, and asserts
the single expected outcome with `assertSame()`. (verify: Running the method passes and the assertion reports expected vs actual on failure)
3. Extract the varying inputs into a `public static function` provider and bind it with
`#[DataProvider('cases')]` so each row becomes its own reported test. (verify: The suite reports one case per provider row with descriptive keys)

## Best practices

- Mark tests and metadata with attributes (`#[Test]`, `#[DataProvider]`, `#[Group]`,
`#[DependsOn]`) instead of the legacy `@test`/`@dataProvider` docblock annotations
- Declare `$this->expectException(DomainException::class)` immediately before the code
that should throw, rather than wrapping the call in a try/catch with a manual fail

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| assertTrue on a comparison expression | On failure the message only says "false is not true", hiding the actual and expected values. | Use the dedicated assertion (`assertSame($expected, $actual)`) so failures report both values. |
| Branching and loops driving assertions | Logic in the test can make it pass without asserting anything, and it duplicates the code under test. | Replace in-test branching with a data provider row per case, keeping each test body straight-line. |
| One test method asserting many behaviors | The first failing assertion stops the method, hiding later failures and obscuring which behavior broke. | Split into focused test methods (or dataset rows) that each verify one behavior with a clear name. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **assertEquals ignores type differences** — `assertEquals('1', 1)` passes because it compares loosely, so a method that
regresses from `int` to numeric-string slips through the test. Fix: Use `assertSame()` for scalars and identity; keep `assertEquals()` only for genuine structural equality.
2. **Non-static data providers are deprecated** — A data provider declared as a non-static method emits a deprecation in PHPUnit 10 and
errors in PHPUnit 11. Fix: Declare every data provider `public static function` and reference it with the `#[DataProvider]` attribute.
3. **Static or property state leaks between tests** — State stored in static properties, or built once in the constructor, persists across
tests in the same class and makes results depend on execution order. Fix: Rebuild all fixtures in `setUp()`, avoid static mutable state, and reset any shared
singletons in `tearDown()`.

## Version notes

- **PHPUnit 10 deprecates annotations for attributes** (PHP >=8.1) — PHPUnit 10 (PHP 8.1+) deprecates metadata annotations in favor of attributes and
requires static data providers; PHPUnit 11 removes the non-static provider path.

## Security

- Not applicable — no I/O, auth, or untrusted input.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/testing/phpunit-basics.yaml`.
- Assert scalars and same-instance expectations with `assertSame()` (strict `===`) and
reserve `assertEquals()` (loose `==`) for structural value equality.
- Mark tests and metadata with attributes (`#[Test]`, `#[DataProvider]`, `#[Group]`,
`#[DependsOn]`) instead of the legacy `@test`/`@dataProvider` docblock annotations.
- Bind a provider with the `#[DataProvider('cases')]` attribute and declare the provider
as a `public static function` returning rows of arguments.
- Declare `$this->expectException(DomainException::class)` immediately before the code
that should throw, rather than wrapping the call in a try/catch with a manual fail.
- Create per-test state in `setUp(): void` (and release it in `tearDown()`), assigning to
instance properties, rather than in the test-class constructor.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [testing/pest-basics](../../testing/pest-basics/SKILL.md)  

<!-- graph-fragment: graph/fragments/testing/phpunit-basics.yaml -->
