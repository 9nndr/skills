---
name: remote-config
description: Server-controlled settings with firebase_remote_config — where each feature keeps its keys and built-in defaults, combining defaults at start-up, parsing JSON values leniently, fetch/activate, realtime updates that apply silently, and choosing Remote Config over a release. Use when adding or changing a Remote Config parameter or when behaviour should change without shipping a new build.
---

# Remote Config (firebase_remote_config)

## Look first

Find where `setDefaults` and `setConfigSettings` are called at start-up, and an existing
feature's config keys + default values.

## Structure

- Each feature owns its parameter: a keys file and a built-in default (often a JSON string) inside
  its `data/datasources/`.
- One place collects every feature's default and passes them to `setDefaults` at start-up, so the
  app behaves sensibly offline and on first launch.
- A `Firebase…DataSource` per feature calls `fetchAndActivate()` and parses the value into a
  nullable DTO — a missing or broken value falls back to the default, never crashes.

## Realtime updates

Listen to `onConfigUpdated`, activate, and re-run the affected checks **silently**. Only interrupt
the user when it truly matters (maintenance mode, a forced update).

## When to use it

Anything that may need to change after release: feed URLs, ad switches and positions, feature
on/off flags, a live stream URL, minimum supported app version, maintenance mode. Never secrets —
Remote Config values are readable by anyone with the app.

## Checklist for a new parameter

1. Key constant + default in the feature.
2. Added to the start-up defaults.
3. Lenient parsing with tests for a missing and a malformed value.
4. Created in the Firebase console for **every** flavor's project.

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
