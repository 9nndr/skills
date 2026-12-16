---
parent-skill: dependency-management
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/composer/dependency-management/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Composer Dependency Management

## Notes

- **Composer 2 tightens platform checks** _(PHP >=7.4)_ — Composer 2 enforces platform requirements more strictly and resolves dependencies
faster than Composer 1; some Composer 1 plugins are incompatible.
