---
parent-skill: hooks-filters
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/hooks-filters/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: WordPress Filter Hooks

## Notes

- **apply_filters_deprecated for renamed filters** _(PHP >=7.4)_ — `add_filter`, `apply_filters`, `remove_filter`, and `apply_filters_deprecated()`
(for gracefully retiring a renamed filter) are stable across WordPress 6.x on
PHP 7.4–8.3.
