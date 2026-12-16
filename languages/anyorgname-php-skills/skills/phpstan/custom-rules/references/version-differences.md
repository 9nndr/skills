---
parent-skill: custom-rules
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/phpstan/custom-rules/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: PHPStan Custom Rules

## Notes

- **Collectors available since PHPStan 1.1** _(PHP >=8.1)_ — The `Collector` interface plus `CollectedDataNode` for cross-file rules has been
available since PHPStan 1.1 and remains the supported approach in 2.x for
whole-program checks.
- **Error identifiers became mandatory in PHPStan 2.0** _(PHP >=8.1)_ — From PHPStan 2.0, every custom rule error must call `->identifier('vendor.name')`
on RuleErrorBuilder or analysis fails; on 1.x the identifier was optional but still
recommended for ignorability.
