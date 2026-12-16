---
parent-skill: module-development
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/drupal/module-development/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Drupal Module Development

## Recipe: Scaffold Module

1. Create `modules/custom/my_module/my_module.info.yml` with `name`, `type: module`, and `core_version_requirement: ^10 || ^11`.
   - Verify: The module appears at /admin/modules under its declared name.
2. Add `my_module.services.yml` defining a service class under `Drupal\my_module\` with its dependencies listed in `arguments`.
   - Verify: `drush ev` can resolve the service from the container without error.
3. Add a `my_module_HOOK()` implementation to `my_module.module`, then run `drush cr` so Drupal discovers it.
   - Verify: The hook fires on the expected event after the cache rebuild.
