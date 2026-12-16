---
parent-skill: vite
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/vite/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Laravel Vite

## Stale hot file makes production point at the dev server

A leftover `public/hot` file makes the @vite directive emit dev-server URLs in production, so assets fail to load.

**Why:** The directive uses the hot file as a signal that the dev server is running; if it is deployed by mistake, browsers request assets from localhost.

**Fix:** Delete `public/hot` on deploy (it is written by `npm run dev` and removed on shutdown) and add it to .gitignore.

## Deploying without running the production build

Deploying without `npm run build` leaves no manifest, so the @vite directive throws a "Vite manifest not found" error.

**Why:** In production, the directive reads `public/build/manifest.json`; if the build step was skipped that file is absent and every page 500s.

**Fix:** Add `npm ci && npm run build` to the deploy pipeline and commit or ship the generated `public/build` output.

## Referencing public assets by literal build path

Hardcoding a hashed path like `/build/assets/app-4f3a.js` breaks on the next build because the hash changes.

**Why:** Vite rehashes filenames on every build for cache busting, so any literal reference to a hashed name is stale after the first rebuild.

**Fix:** Always resolve asset URLs through the @vite directive (or `Vite::asset()` for static files) so the current manifest hash is used.
