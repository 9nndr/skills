---
parent-skill: env-config
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/devops/env-config/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: 12-Factor PHP Configuration

## Notes

- **phpdotenv 5 requires PHP 7.2+ and supports safe loading** _(PHP >=7.4)_ — `vlucas/phpdotenv` v5 supports PHP 7.2 and later and offers `safeLoad()` plus
`->required()->notEmpty()` validation, so the same loader covers 7.4 through 8.4.
