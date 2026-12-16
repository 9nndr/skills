---
parent-skill: plugin-structure
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/plugin-structure/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: WordPress Plugin Structure

## Recipe: Create Mu Plugin

1. Create `wp-content/mu-plugins/acme-platform.php`; a PHP file directly in
mu-plugins is auto-loaded on every request with no activation step.
   - Verify: The file's code runs on every request and the mu-plugin shows under the "Must-Use" tab.
2. Because WordPress only scans files directly in mu-plugins (not subfolders), have
the loader `require` your namespaced code from a subdirectory and boot it on
`plugins_loaded`.
   - Verify: Code in the subdirectory runs and stays organized under a namespace.

## Recipe: Scaffold Plugin

1. Create `my-plugin/my-plugin.php` with a `Plugin Name:` header block (name,
version, `Requires PHP`, `Text Domain`) and `defined('ABSPATH') || exit;` on the
first line after the header.
   - Verify: The plugin appears on the Plugins screen and direct access to the file returns nothing.
2. Put classes under a namespace in `src/`, register a PSR-4 autoloader, and boot the
plugin from a callback on `plugins_loaded` rather than at file scope.
   - Verify: Classes resolve without manual requires and the plugin boots after WordPress is loaded.
3. In the main file call `register_activation_hook(__FILE__, ...)` to create schema
and flush rewrites, `register_deactivation_hook(__FILE__, ...)` for reversible
teardown, and add `uninstall.php` to delete options and tables on removal.
   - Verify: Activation sets up data, deactivation is reversible, and deleting the plugin leaves no orphaned rows.
