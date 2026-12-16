---
parent-skill: custom-rules
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/phpstan/custom-rules/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: PHPStan Custom Rules

## Use a Collector when the check spans files

When a check needs data gathered across the whole codebase (e.g. "this public
method is never called"), implement a `Collector` to emit per-node data and a
companion rule that reads all collected data, rather than trying to decide inside a
single `processNode()`.

**Why:** A rule sees one node at a time with no cross-file memory; collectors are PHPStan's
supported two-phase mechanism for whole-program facts.

## Register rules as tagged services in neon

Register each rule under `services` in `phpstan.neon` with the `phpstan.rules.rule`
tag (or list it under the `rules:` shorthand for zero-arg rules) so PHPStan loads
and dependency-injects it.

**Why:** PHPStan discovers rules through its DI container; an unregistered rule class is
simply never run.

## Test every rule with RuleTestCase and fixtures

Extend `PHPStan\Testing\RuleTestCase`, return the rule from `getRule()`, and assert
expected errors with `analyse([__DIR__ . '/data/fixture.php'], [[message, line]])`
covering both triggering and non-triggering cases.

**Why:** RuleTestCase runs the rule through the real analyser against fixture files, so it
catches false positives and node-type mismatches a unit test would miss.
