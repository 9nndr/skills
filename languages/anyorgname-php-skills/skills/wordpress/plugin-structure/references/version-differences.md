---
parent-skill: plugin-structure
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/plugin-structure/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: WordPress Plugin Structure

## Notes

- **Requires PHP and Requires at least headers** _(PHP >=7.4)_ — The `Requires PHP:` and `Requires at least:` header fields let WordPress block
activation on unsupported PHP or core versions; both are honored on current
WordPress (6.7–6.8) and are the safe floor for a plugin targeting PHP 7.4–8.3.
- **uninstall.php runs in a limited context** _(PHP >=7.4)_ — `uninstall.php` runs with the constant `WP_UNINSTALL_PLUGIN` defined but without
the plugin's own code loaded, so it must be self-contained and guard on that
constant; this behavior is stable across WordPress 6.x.
