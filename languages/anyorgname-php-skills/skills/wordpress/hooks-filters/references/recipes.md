---
parent-skill: hooks-filters
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/hooks-filters/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: WordPress Filter Hooks

## Recipe: Append To Content

1. Write a callback `function (string $content): string` that appends your markup and
returns the full string, escaping any dynamic data first.
   - Verify: The callback returns the original content plus the addition, never null.
2. Register with `add_filter('the_content', 'acme_append')`, and guard with
`is_singular()` and `in_the_loop()` so it only runs on the main post body.
   - Verify: The addition appears at the end of single posts and not in feeds or widgets.
3. Wrap your added text in `apply_filters('acme_append_text', $default)` so other
code can customize it, passing a sensible default as the second argument.
   - Verify: With no listener the default text is used; adding a filter changes it.
