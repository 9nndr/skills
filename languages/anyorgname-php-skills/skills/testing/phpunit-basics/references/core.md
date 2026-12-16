---
parent-skill: phpunit-basics
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/testing/phpunit-basics/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: PHPUnit Testing Basics

## Use PHP attributes for test metadata

Mark tests and metadata with attributes (`#[Test]`, `#[DataProvider]`, `#[Group]`,
`#[DependsOn]`) instead of the legacy `@test`/`@dataProvider` docblock annotations.

**Why:** PHPUnit 10 deprecated metadata annotations; attributes are type-checked, refactor-safe,
and the supported form going forward.

## Assert exceptions with expectException before the call

Declare `$this->expectException(DomainException::class)` immediately before the code
that should throw, rather than wrapping the call in a try/catch with a manual fail.

**Why:** `expectException()` reads clearly and fails the test if no exception is thrown, whereas
a hand-rolled try/catch is verbose and easy to get wrong (a missing `fail()` passes silently).
