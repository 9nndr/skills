---
parent-skill: strategy-readonly-immutability
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-readonly-immutability/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Strategy — Readonly and Immutability

## Notes

- **Immutability discipline is version-agnostic** _(PHP >=7.4)_ — Preferring immutable value objects over mutable shared state is a strategy that
applies to any PHP version; it constrains how the agent shapes state, not which
language features it uses, so it holds from PHP 7.4 upward even where the readonly
keyword is emulated by convention.
