---
parent-skill: hooks-actions
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/hooks-actions/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: WordPress Action Hooks

## Recipe: Enqueue Front Assets

1. Write a function that calls `wp_enqueue_style()` and `wp_enqueue_script()` with a
handle, a URL from `plugins_url()`, dependencies, and a version string.
   - Verify: The function references the correct asset URLs and declares its dependencies.
2. Register the callback with `add_action('wp_enqueue_scripts', 'acme_enqueue')`
(use `admin_enqueue_scripts` for the admin area) so it runs at the enqueue point.
   - Verify: The stylesheet and script appear in the page source with correct dependency order.
3. Inside the callback, guard with conditionals (for example `is_singular('book')`)
so the assets load only on the pages that need them.
   - Verify: The asset is absent on unrelated pages and present only where required.
