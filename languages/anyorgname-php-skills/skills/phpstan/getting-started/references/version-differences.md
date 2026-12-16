---
parent-skill: getting-started
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/phpstan/getting-started/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: PHPStan Getting Started

## Notes

- **Level 10 and level max in PHPStan 2.x** _(PHP >=7.4)_ — PHPStan 2.0 added analysis level 10, and `level: max` is an alias that always
points at the current highest level (10 today); on PHPStan 1.x the top level was 9.
- **phpstan.neon.dist and local override precedence** _(PHP >=7.4)_ — PHPStan auto-discovers `phpstan.neon` then falls back to `phpstan.neon.dist`;
commit the shared config as `phpstan.neon.dist` and let developers add a
gitignored `phpstan.neon` for local-only overrides.
