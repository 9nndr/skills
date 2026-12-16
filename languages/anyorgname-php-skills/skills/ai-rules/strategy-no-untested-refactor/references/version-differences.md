---
parent-skill: strategy-no-untested-refactor
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-no-untested-refactor/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Strategy — No Untested Refactor

## Notes

- **Test-first refactoring is version-agnostic** _(PHP >=7.4)_ — Requiring characterization tests before a refactor is independent of PHP version;
it applies from PHP 7.4 upward and to any test framework in use.
