---
parent-skill: ci-github-actions
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/devops/ci-github-actions/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: PHP CI with GitHub Actions

## Notes

- **setup-php spans PHP 7.4 through 8.4** _(PHP >=7.4)_ — `shivammathur/setup-php` provisions every PHP from 7.4 to 8.4, so the same
matrix job template covers a legacy 7.4 target and a modern 8.4 target.
