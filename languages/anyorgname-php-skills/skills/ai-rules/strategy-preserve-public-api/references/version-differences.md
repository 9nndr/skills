---
parent-skill: strategy-preserve-public-api
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-preserve-public-api/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Strategy — Preserve Public API

## Notes

- **API-preservation discipline is version-agnostic** _(PHP >=7.4)_ — Preserving public signatures and deprecating before removing is a strategy that
applies to any PHP version; it constrains how the agent evolves a contract, not
which language features it uses, so it holds from PHP 7.4 upward.
