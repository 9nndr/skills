---
parent-skill: associations
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/doctrine/associations/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Doctrine Associations

## Notes

- **ORM 3 uses native lazy objects where available** _(PHP >=8.1)_ — Doctrine ORM 3 generates lazy proxies with less reliance on the proxy generator,
using PHP native lazy objects on supported runtimes; behavior of lazy loading is
unchanged for application code.
