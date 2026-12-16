---
parent-skill: entity-api
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/drupal/entity-api/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Drupal Entity API

## Notes

- **PHP attribute entity definitions arrived in Drupal 10.2** _(PHP >=8.1)_ — From Drupal 10.2 entity types can be declared with PHP 8 attributes (`#[ContentEntityType]`); earlier versions require the doctrine-style `@ContentEntityType` annotation.
