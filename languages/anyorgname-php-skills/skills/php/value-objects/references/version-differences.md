---
parent-skill: value-objects
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/php/value-objects/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Value Objects

## Notes

- **Readonly properties added in PHP 8.1** _(PHP >=8.1)_ — `readonly` properties, which value objects use for immutability, are available from
PHP 8.1; combine them with constructor property promotion for concise definitions.
- **Readonly classes added in PHP 8.2** _(PHP >=8.2)_ — From PHP 8.2 a whole class can be marked `readonly`, making every property readonly
automatically — a natural fit for value objects.
- **Reinitializing readonly properties on clone in PHP 8.3** _(PHP >=8.3)_ — From PHP 8.3, `__clone()` may reinitialize `readonly` properties, enabling clone-based
`with*()` copies that were impossible on 8.1 and 8.2.
