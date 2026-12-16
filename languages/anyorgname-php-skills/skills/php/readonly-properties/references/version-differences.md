---
parent-skill: readonly-properties
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/php/readonly-properties/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Readonly Properties

## Notes

- **Readonly properties introduced in PHP 8.1** _(PHP >=8.1)_ — The per-property `readonly` modifier arrived in PHP 8.1; it requires a typed property and allows a single in-scope write.
- **Readonly classes added in PHP 8.2** _(PHP >=8.2)_ — PHP 8.2 added `readonly class`, which marks every declared property readonly and blocks dynamic properties.
