---
parent-skill: dependency-inversion
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/architecture/dependency-inversion/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Dependency Inversion Principle

## Notes

- **Pure interfaces sharpened by PHP 8.1 types** _(PHP >=8.1)_ — PHP 8.1 enums, `never` return types, and readonly promotion let role interfaces and their
injected implementations be expressed precisely without framework helpers.
- **New in initializers eases default wiring in PHP 8.1+** _(PHP >=8.1)_ — From PHP 8.1, `new` in parameter default values lets a class declare a sensible default
implementation while still allowing the composition root to override it.
