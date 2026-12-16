---
parent-skill: vite
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/vite/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Laravel Vite

## Recipe: Setup Vite Assets

1. In `vite.config.js`, register the `laravel()` plugin with an `input` array listing
`resources/css/app.css` and `resources/js/app.js` and set `refresh: true`.
   - Verify: `npm run build` emits files under `public/build` with a `manifest.json`
2. In the Blade layout `<head>`, add `@vite(['resources/css/app.css', 'resources/js/app.js'])`
so both entry points are loaded through the directive.
   - Verify: The rendered page includes the CSS and JS tags Vite generates
3. Run `npm run dev` while developing for hot module reload, and run `npm run build`
in the deploy pipeline to produce the versioned production bundle.
   - Verify: Local edits hot-reload; a production deploy serves hashed files with no dev server
