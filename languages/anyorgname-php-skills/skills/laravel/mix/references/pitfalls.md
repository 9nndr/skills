---
parent-skill: mix
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/laravel/mix/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Laravel Mix

## mix() throws when the manifest is missing

Calling `mix()` before running a build (or without `.version()`) throws because `mix-manifest.json` does not exist.

**Why:** The mix() helper reads the manifest to resolve hashes; an absent manifest surfaces as an exception on every request.

**Fix:** Run `npm run prod` (with `.version()` chained) so the manifest is generated before the view renders.

## Newer Node versions break the aging webpack toolchain

Laravel Mix pins an older webpack stack, so a recent Node.js can fail the build with OpenSSL or loader errors.

**Why:** Mix is in maintenance mode and does not track newer Node/webpack releases, so upgrades outpace its dependencies.

**Fix:** Pin a Node version known to work (or set NODE_OPTIONS=--openssl-legacy-provider) for the legacy build, and plan the migration to laravel/vite.
