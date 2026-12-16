---
parent-skill: vite
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/vite/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Laravel Vite

## Declare every entry point in the laravel plugin input

List each CSS and JS entry point in the `laravel()` plugin `input` array inside
`vite.config.js`; the @vite directive can only load paths declared there.

**Why:** Vite treats the `input` array as the build graph roots, so an omitted entry is
never bundled and the directive raises a manifest-lookup error for it.

## Import CSS from JS entry points to bundle it

Import stylesheets from a JS entry (for example `import '../css/app.css'` in
`resources/js/app.js`) so Vite processes them, or list the CSS file directly in
the plugin `input` array.

**Why:** Vite only bundles assets reachable from an entry point, so a stylesheet that is
neither imported nor declared as input is silently left out of the build.

## Enable refresh to reload Blade changes during dev

Set `refresh: true` on the `laravel()` plugin in `vite.config.js` so edits to
Blade views and routes trigger a full-page reload through the Vite dev server.

**Why:** Without refresh, Vite reloads only JS and CSS modules; server-rendered Blade
changes are missed until a manual browser reload.
