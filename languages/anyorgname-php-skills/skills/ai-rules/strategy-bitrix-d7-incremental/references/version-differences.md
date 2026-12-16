---
parent-skill: strategy-bitrix-d7-incremental
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-bitrix-d7-incremental/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Strategy — Incremental Bitrix D7 Migration

## Notes

- **Incremental-migration discipline is version-agnostic** _(PHP >=7.4)_ — Migrating Bitrix legacy code to D7 incrementally is a strategy that applies across
PHP versions Bitrix supports; it constrains how the agent sequences the migration,
not which language features it uses, so it holds from PHP 7.4 upward.
