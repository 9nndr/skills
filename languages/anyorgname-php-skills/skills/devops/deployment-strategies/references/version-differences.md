---
parent-skill: deployment-strategies
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/devops/deployment-strategies/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: PHP Deployment Strategies

## Notes

- **opcache_reset behavior is unchanged across PHP 7.4 through 8.4** _(PHP >=7.4)_ — The graceful FPM reload signal (`SIGUSR2`) and `opcache_reset()` semantics are
stable from PHP 7.4 through 8.4, so the same reload step works across versions.
