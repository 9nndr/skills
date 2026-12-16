---
parent-skill: routing-controllers
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/drupal/routing-controllers/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Drupal Routing and Controllers

## Notes

- **Route match and request injection stable since Drupal 8** _(PHP >=8.1)_ — Controllers can type-hint `RouteMatchInterface` and `Request` parameters for automatic injection; this Symfony-based dispatch has been stable since Drupal 8 and continues in 10/11.
