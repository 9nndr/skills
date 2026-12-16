---
name: mix
description: >-
  Maintain legacy Laravel Mix asset pipelines (webpack.mix.js) — kept only for existing configs. New
  Laravel apps use Vite; prefer laravel/vite for any new or migrating frontend build. Use when the
  user must maintain or debug an existing webpack.mix.js Laravel Mix asset pipeline that has not
  been migrated to Vite; the user needs to fix or explain the `mix()` Blade helper and the
  mix-manifest.json it reads in a legacy project; the user needs to edit webpack.mix.js chained
  calls such as mix.js, mix.sass, or mix.version in a legacy build. Keywords: mix, webpack, assets,
  legacy, laravel.
license: MIT
metadata:
  author: php-skills/maintainers
  skillSchemaVersion: 2
  version: 1.0.0
  tier: '1'
  pack: laravel
  status: stable
  maturity: deprecated
  trust:
    score: 0.45
    label: deprecated
    policy: offer-migration
  lifecycle: deprecated
  deprecation:
    since: '2026-01-15'
    remove-after: '2028-01-15'
    reason: Laravel Mix is no longer the default; use Vite for asset bundling.
    superseded-by: laravel/vite
  review-by: '2027-06-01'
  php: '>=7.4'
  framework: laravel
  framework-min: '8.0'
  framework-max: 11.x
  tags:
    - mix
    - webpack
    - assets
    - legacy
    - laravel
    - vite
    - migration
    - new-project
    - manifest
    - build
    - error-handling
    - node
  quality:
    score: 76
    display: 76 / 100
    computed-at: deterministic
---

<!-- generated: do not edit — source: knowledge/atoms/laravel/mix/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Laravel Mix

> **⚠ Deprecated** — superseded by [laravel/vite](../../laravel/vite/SKILL.md). Laravel Mix is no longer the default; use Vite for asset bundling. Removal planned: 2028-01-15.

## When to use

- The user must maintain or debug an existing webpack.mix.js Laravel Mix asset pipeline that has not been migrated to Vite.
- The user needs to fix or explain the `mix()` Blade helper and the mix-manifest.json it reads in a legacy project.
- The user needs to edit webpack.mix.js chained calls such as mix.js, mix.sass, or mix.version in a legacy build.

## When NOT to use

- Do not use this skill to design the target Vite setup when migrating away from Mix; use laravel/vite for the destination pipeline.
- Do not use this skill for a new Laravel app or a fresh asset pipeline; use laravel/vite instead.

## Core guidance

- **Chain mix.version for cache-busted output** — Chain `.version()` in `webpack.mix.js` so Mix appends a content hash and writes
`mix-manifest.json`; resolve the file in Blade with the `mix()` helper.

## Quick recipe

1. In `webpack.mix.js`, keep the compile chain (for example `mix.js('resources/js/app.js', 'public/js')`
and `mix.sass(...)`) and chain `.version()` so output is hashed. (verify: `npm run prod` regenerates `public/js` and `mix-manifest.json`)
2. In the Blade layout, load the compiled assets with `{{ mix('js/app.js') }}` and
`{{ mix('css/app.css') }}` so the current hashed paths are resolved. (verify: The rendered page links the hashed files listed in mix-manifest.json)

## Best practices

- In Blade, reference compiled assets with `{{ mix('js/app.js') }}` so the current
hashed path is read from `mix-manifest.json` rather than hardcoding the filename
- Run `npm run dev` for an unminified build while developing and `npm run prod`
for a minified, versioned build on deploy; both invoke Mix via the package scripts

## Common mistakes

1. **mix() throws when the manifest is missing** — Calling `mix()` before running a build (or without `.version()`) throws because `mix-manifest.json` does not exist. Fix: Run `npm run prod` (with `.version()` chained) so the manifest is generated before the view renders.
2. **Newer Node versions break the aging webpack toolchain** — Laravel Mix pins an older webpack stack, so a recent Node.js can fail the build with OpenSSL or loader errors. Fix: Pin a Node version known to work (or set NODE_OPTIONS=--openssl-legacy-provider) for the legacy build, and plan the migration to laravel/vite.

## Version notes

- **Mix is in maintenance mode from Laravel 9** — From Laravel 9 onward Vite is the scaffolded default and Laravel Mix is in maintenance mode; Laravel 8 shipped Mix by default.

## Security

- Not applicable — no I/O, auth, or untrusted input.

## Testing

- Activation and decision behavior are verified in `eval/scenarios/laravel/mix.yaml`.

## Additional resources

- [references/core.md](references/core.md)
- [references/pitfalls.md](references/pitfalls.md)
- [references/recipes.md](references/recipes.md)
- [references/version-differences.md](references/version-differences.md)
