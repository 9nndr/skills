---
parent-skill: hooks-actions
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/hooks-actions/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: WordPress Action Hooks

## Notes

- **current_action and do_action_ref_array availability** _(PHP >=7.4)_ — `add_action`, `do_action`, `remove_action`, and helpers like `current_action()`,
`doing_action()`, and `do_action_ref_array()` are long-stable and present across
WordPress 6.x with PHP 7.4–8.3.
