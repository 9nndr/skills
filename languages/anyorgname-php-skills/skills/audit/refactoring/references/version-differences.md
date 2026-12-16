---
parent-skill: refactoring
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/audit/refactoring/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Audit — Refactoring Smells

## Notes

- **Analyzer capabilities scale with PHP version** _(PHP >=7.4)_ — The audit applies to PHP >=7.4 through 8.4, but static-analysis fidelity grows with the
version: typed properties, enums, and readonly on 8.x let PHPStan and Psalm resolve
dead code and unused symbols far more precisely than on 7.4's looser types.
