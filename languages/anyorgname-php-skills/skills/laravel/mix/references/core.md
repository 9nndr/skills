---
parent-skill: mix
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/mix/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Laravel Mix

## Resolve versioned assets with the mix() helper

In Blade, reference compiled assets with `{{ mix('js/app.js') }}` so the current
hashed path is read from `mix-manifest.json` rather than hardcoding the filename.

**Why:** The `mix()` helper keeps templates in sync with the versioned output, so a rebuilt
hash does not require editing the view.

## Use the Mix npm scripts for dev and prod builds

Run `npm run dev` for an unminified build while developing and `npm run prod`
for a minified, versioned build on deploy; both invoke Mix via the package scripts.

**Why:** The `prod` script sets NODE_ENV=production so Mix minifies and applies versioning
that the plain `dev` build skips.
