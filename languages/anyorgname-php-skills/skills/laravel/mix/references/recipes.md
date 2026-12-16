---
parent-skill: mix
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/mix/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Laravel Mix

## Recipe: Maintain Mix

1. In `webpack.mix.js`, keep the compile chain (for example `mix.js('resources/js/app.js', 'public/js')`
and `mix.sass(...)`) and chain `.version()` so output is hashed.
   - Verify: `npm run prod` regenerates `public/js` and `mix-manifest.json`
2. In the Blade layout, load the compiled assets with `{{ mix('js/app.js') }}` and
`{{ mix('css/app.css') }}` so the current hashed paths are resolved.
   - Verify: The rendered page links the hashed files listed in mix-manifest.json
