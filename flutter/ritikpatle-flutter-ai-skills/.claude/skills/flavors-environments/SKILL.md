---
name: flavors-environments
description: Running and building development, staging and production flavors — one entry point per flavor with a safe production default, app ids and names per flavor, a Firebase project per flavor, build-time switches with --dart-define, and deciding whether a value belongs in a flavor, a dart-define, remote config, or the server. Use when running or building an environment, adding a per-environment value, or adding a flavor.
---

# Flavors and environments

## Look first

Check `android/app/build.gradle(.kts)` (`productFlavors`), the Xcode schemes, the `lib/main_*.dart`
entry points and the flavor config class.

## Setup

| Flavor | Entry point | Android id | Purpose |
|---|---|---|---|
| `development` | `lib/main_development.dart` | `<appId>.dev` | daily work, dev backend and Firebase |
| `staging` | `lib/main_staging.dart` | `<appId>.staging` | QA / client testing |
| `production` | `lib/main_production.dart` | `<appId>` | store releases |

- Always run the pair: `flutter run --flavor <f> -t lib/main_<f>.dart`.
- Keep `lib/main.dart` as a fail-safe that runs **production** when `-t` is forgotten.
- Separate entry points let dev-only tools (an HTTP inspector) be imported only in dev/staging, so
  production never contains them. (`net_inspector` Setup B puts the development/staging entry
  points in `dev/` instead — run them with `-t dev/main_<f>.dart`; see `http-inspector`.)
- Each flavor: its own app name and id (so all three install side by side), Firebase project,
  Xcode scheme, and — if used — its own over-the-air patch app.

## Where a value goes

| Value | Put it in |
|---|---|
| Fixed per build (app id, name, Firebase project, API base URL) | the flavor |
| Build-time switch (mock vs real API) | `--dart-define`, read once in a config class |
| Might change after release (URLs, flags, minimum version) | remote config |
| Secrets | the server — never the app |

## Adding a flavor

Gradle flavor + iOS scheme/configuration + entry point + Firebase project and options + CI matrix
entry + patch-tool app id.

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
