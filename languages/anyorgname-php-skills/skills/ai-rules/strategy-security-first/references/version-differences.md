---
parent-skill: strategy-security-first
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-security-first/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Strategy — Security First

## Notes

- **Security-first discipline is version-agnostic** _(PHP >=7.4)_ — Treating external data as hostile and choosing safe defaults is a strategy that
applies to any PHP version; it constrains how the agent reasons about trust, not
which language features it uses, so it holds from PHP 7.4 upward.
