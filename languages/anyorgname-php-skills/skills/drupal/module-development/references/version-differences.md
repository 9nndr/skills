---
parent-skill: module-development
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/drupal/module-development/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Drupal Module Development

## Notes

- **core_version_requirement replaced core key in Drupal 9** _(PHP >=8.1)_ — From Drupal 9, `.info.yml` must use `core_version_requirement` with a semver constraint; the old `core: 8.x` key is removed in Drupal 10.
