---
name: pest-basics
description: >-
  Write expressive PHP tests with Pest — the `test()`/`it()` functions, the `expect()` API,
  datasets, hooks, higher-order tests, groups, and arch tests. Use when the user wants to convert an
  existing PHPUnit test class into Pest's function-style syntax; the user wants to run the same Pest
  test across many cases using a dataset; the user wants to write a Pest test using `test()` or
  `it()` with the `expect()` API. Keywords: pest, testing, php81, expectations, datasets.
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
    - pest
    - testing
    - php81
    - expectations
    - datasets
    - phpunit
    - php80
    - legacy
    - hooks
    - closures
    - expect
    - setup
  related:
    - ai-rules/strategy-test-driven
    - laravel/eloquent-relationships
    - phpstan/getting-started
    - security/sql-injection-prevention
    - testing/phpunit-basics
    - testing/security-testing
  quality:
    score: 100
    display: 100 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/testing/pest-basics/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pest PHP Testing Basics

## When to use

- The user wants to convert an existing PHPUnit test class into Pest's function-style syntax.
- The user wants to run the same Pest test across many cases using a dataset.
- The user wants to write a Pest test using `test()` or `it()` with the `expect()` API.

## When NOT to use

- Do not use this skill when the project standard is plain PHPUnit TestCase classes and Pest is not installed.
- Do not target Pest 2/3 when the runtime is PHP 8.0 or earlier; stay on the last compatible Pest line or plain PHPUnit.

## Core guidance

- **Use datasets instead of copy-pasted tests** — When the same test body runs over several inputs, bind a dataset with
`->with([...])` instead of duplicating the `test()` block per case.
- **Prefer the expect() API over bare assertions** — Assert with the fluent `expect($value)->toBe(...)` API rather than PHPUnit's
`$this->assertSame(...)`, chaining expectations with `->and(...)`.
- **Choose it() for behavior specs and test() for plain cases** — Use `it('does something', ...)` when the description reads as a behavior spec
(Pest prepends "it"); use `test('description', ...)` for free-form case names.

## Quick recipe

1. Add Pest with `composer require pestphp/pest --dev` and run `./vendor/bin/pest --init`. (verify: `./vendor/bin/pest` runs and reports 0 tests without error)
2. In `tests/Feature`, add `it('adds numbers', function () { expect(add(1, 2))->toBe(3); });`. (verify: `./vendor/bin/pest` shows the test passing)
3. Replace duplicated cases by appending `->with([[1, 2, 3], [2, 2, 4]])` and reading
the row values as closure parameters. (verify: The runner reports one passing test per dataset row)

## Best practices

- Put per-test setup in a `beforeEach(function () { ..
- Tag slow or category-specific tests with `->group('slow')` so CI can include or
exclude them via `pest --group=slow` or `pest --exclude-group=slow`
- When a test only asserts on a single subject, chain expectations directly off
`test(...)` (a higher-order test) instead of writing a closure body

## Anti-patterns

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Restating expect() instead of chaining | Restating the subject hides the relationship between assertions and adds noise that<br>Pest's chaining API is designed to remove. | Chain related checks with `->and(...)`, e.g. `expect($user->name)->toBe('A')->and($user->email)->toBe('a@x')`. |
| Sharing mutable state across tests via globals | Tests must be independent; order-dependent state makes failures non-deterministic<br>and breaks parallel or filtered runs. | Recreate fixtures in `beforeEach()` so each test starts from a known, isolated state. |
| Re-declaring TestCase classes in Pest files | Mixing a class wrapper with function-style tests defeats Pest's concise syntax and<br>duplicates what `Pest.php`'s `uses()` binding already provides. | Bind the base test case once in `Pest.php` with `uses(TestCase::class)->in('Feature')` and keep files function-style. |

See [references/anti-patterns.md](references/anti-patterns.md).

## Common mistakes

1. **Dataset arguments must be consumed by the closure** — A `->with([...])` dataset passes each row as closure arguments; forgetting to
declare those parameters silently ignores the data and runs the same assertion. Fix: Declare one closure parameter per dataset column and assert against it.
2. **Arrow functions break $this binding in tests** — Using an arrow function (`fn () => ...`) for a `test()` body loses Pest's `$this`
binding, so `beforeEach()` state is unreachable. Fix: Use a full `function () { ... }` closure for any test that reads `$this`.
3. **toBe compares identity, not equality** — `expect($a)->toBe($b)` uses strict `===`, so comparing two equal-but-distinct
arrays or objects fails even though their contents match. Fix: Use `toEqual()` for structural equality and reserve `toBe()` for scalars and same-instance checks.

## Version notes

- **Architecture tests ship with Pest 2 and later** (PHP >=8.1) — The `arch()` API for architecture tests (`arch()->expect('App')->toUseStrictTypes()`)
is available from Pest 2, with more presets added in Pest 3.
- **Pest 3 requires PHP 8.1 and PHPUnit 11** (PHP >=8.1) — Pest 3 targets PHP 8.1+ and runs on PHPUnit 11; on PHP 8.0 stay on the last
compatible Pest 1/2 line or use plain PHPUnit.

## Security

- Not applicable — no I/O, auth, or untrusted input.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/testing/pest-basics.yaml`.
- Put per-test setup in a `beforeEach(function () { ... })` hook and expose state
via `$this`, rather than repeating arrangement code in every test closure.
- When the same test body runs over several inputs, bind a dataset with
`->with([...])` instead of duplicating the `test()` block per case.
- Assert with the fluent `expect($value)->toBe(...)` API rather than PHPUnit's
`$this->assertSame(...)`, chaining expectations with `->and(...)`.
- Tag slow or category-specific tests with `->group('slow')` so CI can include or
exclude them via `pest --group=slow` or `pest --exclude-group=slow`.
- When a test only asserts on a single subject, chain expectations directly off
`test(...)` (a higher-order test) instead of writing a closure body.
- Use `it('does something', ...)` when the description reads as a behavior spec
(Pest prepends "it"); use `test('description', ...)` for free-form case names.

## Additional resources

- [references/anti-patterns.md](references/anti-patterns.md)
- [references/core.md](references/core.md)
- [references/examples.md](references/examples.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)

## Knowledge graph

**Related:** [ai-rules/strategy-test-driven](../../ai-rules/strategy-test-driven/SKILL.md), [laravel/eloquent-relationships](../../laravel/eloquent-relationships/SKILL.md), [phpstan/getting-started](../../phpstan/getting-started/SKILL.md), [security/sql-injection-prevention](../../security/sql-injection-prevention/SKILL.md), [testing/phpunit-basics](../../testing/phpunit-basics/SKILL.md), [testing/security-testing](../../testing/security-testing/SKILL.md)  

<!-- graph-fragment: graph/fragments/testing/pest-basics.yaml -->
