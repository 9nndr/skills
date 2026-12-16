---
parent-skill: strategy-test-driven
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-test-driven/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Strategy — Test-Driven Changes

## Notes

- **Test-driven discipline is version-agnostic** _(PHP >=7.4)_ — Writing a failing test first and keeping the suite green is a strategy that
applies to any PHP version; it constrains the order in which the agent works,
not which language features it uses, so it holds from PHP 7.4 upward.
