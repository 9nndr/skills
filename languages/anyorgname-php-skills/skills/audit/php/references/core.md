---
parent-skill: php
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/audit/php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: PHP Codebase Audit

## Flag classmap and non-PSR-4 autoload smells

Inspect `composer.json` autoload for `files`/`classmap` sprawl, `require` of PHP
files, and namespace-to-path mismatches; flag them as findings and prefer PSR-4
with an optimized classmap for production.

**Why:** Autoload smells slow bootstrap and hide dead code, and non-PSR-4 layouts block tooling and refactors.

## Audit runtime ini for risky and legacy directives

Check the effective `php.ini` for legacy or risky directives — `display_errors=On`
in production, `error_reporting` hiding deprecations, a low `memory_limit`, or a
short `max_execution_time` — and record each as a finding with the observed value.

**Why:** ini drift causes silent deprecation blindness and production instability that source code alone does not reveal.
