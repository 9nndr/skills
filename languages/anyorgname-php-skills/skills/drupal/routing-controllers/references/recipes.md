---
parent-skill: routing-controllers
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/drupal/routing-controllers/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Drupal Routing and Controllers

## Recipe: Add Route

1. Add a route to `MODULE.routing.yml` with `path`, `defaults._controller`, `defaults._title`, and a `requirements` access rule.
   - Verify: The path resolves to the controller after `drush cr`.
2. Create a controller under `src/Controller/` extending `ControllerBase`, inject services in `create()`, and return a render array from the method.
   - Verify: Visiting the path renders the expected markup.
3. Run `drush cr`, then confirm an authorized user reaches the page and an unauthorized user gets 403.
   - Verify: Access matches the declared `requirements`.
