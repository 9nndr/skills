---
parent-skill: plugin-structure
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/plugin-structure/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: WordPress Plugin Structure

## Choose an mu-plugin only for always-on infrastructure

Ship a normal plugin (activatable, distributable) by default; use an mu-plugin
(`wp-content/mu-plugins`) only for must-use infrastructure that admins must never
disable and that has no activation UI.

**Why:** Mu-plugins auto-load with no activation hook and cannot be deactivated from the
admin, which is right for platform guardrails but wrong for user-facing features.

## Autoload classes with Composer PSR-4 or a small SPL loader

Load classes with a PSR-4 autoloader — Composer's `vendor/autoload.php` if you
have dependencies, otherwise a small `spl_autoload_register` mapping your
namespace to the `src/` directory — instead of a wall of `require` calls.

**Why:** Autoloading loads only the classes a request actually uses, keeps the main file
thin, and scales without editing includes every time you add a class.

## Keep the main file thin and defer boot to init

Keep the main plugin file to the header, constants, the autoloader include, and
hook registration; do the real work in classes loaded on `plugins_loaded` or
`init`, not at file scope.

**Why:** Running logic at file scope executes before WordPress is fully loaded, so
translations, other plugins, and the current user are not yet available.
