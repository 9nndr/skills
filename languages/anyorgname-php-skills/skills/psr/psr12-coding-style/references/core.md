---
parent-skill: psr12-coding-style
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/psr/psr12-coding-style/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: PSR-12 Coding Style

## Enforce the style with a fixer in CI

Run an auto-fixer (PHP-CS-Fixer or phpcbf) locally and a checker (phpcs) in CI against
the PSR-12 ruleset so style is applied mechanically, not reviewed by hand.

**Why:** Machine enforcement keeps style out of code review entirely and guarantees the whole
codebase stays uniform without human effort.

## Declare visibility and order modifier keywords

Declare visibility on every property, method, and class constant, and order modifiers
as `abstract`/`final` then visibility then `static`.

**Why:** Explicit, consistently ordered modifiers remove ambiguity and match the canonical form
the tooling expects, so reviews focus on logic rather than keyword order.
