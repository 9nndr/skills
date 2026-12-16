---
parent-skill: plugin-structure
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/wordpress/plugin-structure/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: WordPress Plugin Structure

## Bundling Composer vendor without scoping

Shipping an unscoped Composer `vendor/` directory means two plugins that bundle
different versions of the same library fatally clash on the first one loaded.

**Why:** WordPress shares one PHP process, so the first plugin to autoload a class wins and
the second plugin runs against an incompatible version, causing subtle failures or fatals.

**Fix:** Scope bundled dependencies (for example with php-scoper) into your own namespace,
or depend only on libraries unlikely to collide, so each plugin loads its own copy.

## Registering activation hook from the wrong file

`register_activation_hook(__FILE__, ...)` must be called with the main plugin
file's path; calling it from an included file (a different `__FILE__`) silently
never fires.

**Why:** WordPress matches the hook against the main plugin file path, so a wrong __FILE__ means activation setup never runs.

**Fix:** Register activation, deactivation, and uninstall hooks in the main plugin file so
`__FILE__` resolves to the file WordPress activated, or pass the main file path
explicitly.

## Calling flush_rewrite_rules on every request

Calling `flush_rewrite_rules()` on `init` (on every page load) instead of once in
the activation hook rebuilds the rewrite rules on every request.

**Why:** Flushing rewrites is expensive and, run per-request, adds noticeable latency to the whole site.

**Fix:** Register post types and rewrites on `init`, but call `flush_rewrite_rules()` only
inside the activation hook (and deactivation), never on the normal request path.

## Loading the text domain too early

Calling `load_plugin_textdomain()` at file scope or before `init` means the
translation files are not yet available, so strings render untranslated.

**Why:** WordPress registers locale and translation infrastructure around init, so earlier calls no-op silently.

**Fix:** Hook `load_plugin_textdomain()` to `init` (or later) so translations are loaded when they are ready.
