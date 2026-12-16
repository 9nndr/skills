---
parent-skill: plugin-structure
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/plugin-structure/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: WordPress Plugin Structure

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Deleting user data in the deactivation hook | Deactivation is meant to be temporary and reversible; wiping data there destroys it on a routine deactivate/reactivate or during updates. | Keep deactivation reversible (unschedule events, flush rewrites) and put permanent<br>data removal in `uninstall.php` or a register_uninstall_hook callback. |
| Running plugin logic at file scope | File-scope code runs before WordPress is fully booted, so translations, other plugins, and the current user may be missing, and errors are hard to trace. | Register hooks in the main file and put the actual work in callbacks on<br>`plugins_loaded` or `init`. |
| A wall of require statements instead of autoloading | Manual includes load classes the request never uses, bloat the main file, and must be edited by hand for every new class. | Use a PSR-4 autoloader — Composer's `vendor/autoload.php` or a small<br>`spl_autoload_register` mapping your namespace to `src/` — so classes load on demand. |
| Unprefixed global functions and classes | WordPress loads all plugins into one global scope, so a generic name fatally redeclares against another plugin or core. | Wrap code in a namespace (`namespace Acme\MyPlugin;`) or prefix every symbol with a<br>unique vendor slug. |
