---
parent-skill: mvc
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/laminas/mvc/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Laminas MVC

## Recipe: Add Module

1. Create `module/User/src/Module.php` returning a `getConfig()` that requires
`config/module.config.php`, then add `'User'` to `config/modules.config.php`.
   - Verify: `php public/index.php` boots without a missing-module error
2. In `module.config.php`, add a `router` entry mapping the path to the controller
and action, and register the controller under `controllers` with a factory.
   - Verify: Hitting the route dispatches the action instead of returning a 404
3. Register the module's domain services under `service_manager` and let the
controller factory pull them from the container.
   - Verify: The controller receives its dependency without any `new` call
