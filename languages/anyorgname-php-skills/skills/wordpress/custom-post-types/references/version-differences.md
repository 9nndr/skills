---
parent-skill: custom-post-types
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/custom-post-types/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: WordPress Custom Post Types

## Notes

- **register_post_meta available since WordPress 4.6** _(PHP >=7.4)_ — `register_post_meta()` with per-key `show_in_rest` has been available since
WordPress 4.6 (the object-subtype form since 4.9.8); before it, meta had to be
registered with the lower-level register_meta.
- **show_in_rest and the block editor require WordPress 4.6+/5.0+** _(PHP >=7.4)_ — The `show_in_rest` argument has been available since WordPress 4.6 and is what
makes a post type editable in the block editor introduced in WordPress 5.0;
older cores fall back to the classic editor.
