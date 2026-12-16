---
parent-skill: enums
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/php/enums/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: PHP Enums

## Notes

- **Enums introduced in PHP 8.1** _(PHP >=8.1)_ — Enumerations (pure and backed), `cases()`, `from()`, and `tryFrom()` are available from PHP 8.1.
- **Typed class constants complement enums in PHP 8.3** _(PHP >=8.3)_ — From PHP 8.3, constants declared on an enum can be typed, tightening contracts shared via interfaces.
- **PHP 8.5 enum refinements** _(PHP >=8.5)_ — PHP 8.5 refines enum constant handling; no code changes are required when
migrating enum-heavy code from 8.4 to 8.5.
