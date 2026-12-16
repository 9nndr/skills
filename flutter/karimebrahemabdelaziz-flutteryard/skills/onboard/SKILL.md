---
name: onboard
description: Profile a Flutter project and write .flutteryard/profile.md — detect state management, routing, DI, codegen, Widgetbook version, design tokens, test setup, and Maestro. Run this first in any Flutter repo, or when FlutterYard skills seem to be guessing about the project's conventions. Also use to refresh a stale profile after an SDK upgrade.
allowed-tools: Bash, Read, Grep, Glob, Write, Edit
---

# onboard — learn this project before touching it

Every other FlutterYard skill reads `.flutteryard/profile.md`. This skill writes it.

The point is not documentation. It is **preventing the kit from imposing its opinions on a codebase
that already made different, legitimate choices.** A Bloc project gets Bloc advice because this file
says `state: bloc`.

## When this applies

- No `.flutteryard/profile.md` exists (the SessionStart hook will say so).
- The profile is >30 days old, or the Flutter version drifted.
- The project changed something structural — adopted Widgetbook, switched routers, added melos.

**Not** for re-running casually. The profile is cheap to read and expensive to churn.

## Process

### 1. Detect, don't assume

Run these and read the output. Do not infer a field you did not observe.

```bash
flutter --version                                  # or `fvm flutter --version` if .fvmrc exists
cat pubspec.yaml
ls -a                                              # melos.yaml, .fvmrc, analysis_options.yaml
find . -name "*.stories.dart" -not -path "*/build/*" | head
find . -name "main.directories.g.dart" -o -name "widgetbook*.dart" | grep -v build | head
ls .maestro 2>/dev/null; ls test/ integration_test/ 2>/dev/null

# which locales the app actually ships — Gate 1 renders against exactly these
cat l10n.yaml 2>/dev/null
ls lib/l10n/*.arb lib/**/l10n/*.arb 2>/dev/null
grep -rn "supportedLocales" --include=*.dart lib | head
```

Map dependencies to profile fields:

| Found in `pubspec.yaml` | Field |
|---|---|
| `flutter_riverpod` / `hooks_riverpod` / `riverpod_annotation` | `state: riverpod` |
| `flutter_bloc` / `bloc` | `state: bloc` |
| `provider` (and no riverpod) | `state: provider` |
| `get` | `state: getx` |
| none of the above | `state: setstate` |
| `go_router` / `auto_route` | `routing:` |
| `get_it` / `injectable` | `di:` |
| `freezed` / `json_serializable` / `riverpod_generator` / `auto_route_generator` | `codegen: [...]` |
| `widgetbook: ^3` / `widgetbook_annotation` | `widgetbook.version: 3` |
| `widgetbook: ^4` **or** any `*.stories.dart` present | `widgetbook.version: 4` |
| `alchemist` / `golden_toolkit` | `test.golden:` |
| `mocktail` / `mockito` | `test.mocks:` |
| `very_good_analysis` / `flutter_lints` | `lints:` |

**Widgetbook v4 is still prerelease** (`4.0.0-beta.*`); v3 is the stable line. Record what the
project actually has — the `widgetbook` skill branches on this field and the two APIs are unrelated.

**`i18n.locales` is load-bearing, not decorative.** Derive it from `*.arb` filenames
(`app_ar.arb` → `ar`), `l10n.yaml`, or `supportedLocales`. Gate 1 fails a widget that was never
rendered in a locale listed here, so an over-broad guess creates false failures and an under-broad
one lets RTL bugs through. If the app ships no localisation at all, write `locales: []` — the locale
check then reports **SKIPPED with a reason**, which is an honest result. Set `rtl: true` when any
listed locale is RTL (`ar`, `he`, `fa`, `ur`).

### 2. Detect structure from the tree, not from the docs

```bash
find lib -maxdepth 2 -type d | head -40
```

- `lib/features/<name>/{data,domain,presentation}` → `structure: feature-first`
- `lib/{models,views,services,repositories}` → `structure: layer-first`
- Both patterns present → `structure: mixed`, and say so in Notes. Mixed is a finding, not a failure.

### 3. Record a real baseline

Run them. Record the actual numbers — they are what later gates compare against.

```bash
dart analyze          # -> baseline.analyze
flutter test          # -> baseline.tests
```

If either is already failing, **record that and stop to tell the user**. Do not begin feature work in
a red repo; you will not be able to tell your breakage from the pre-existing breakage.

### 4. Find the design tokens

Look for `ThemeExtension` subclasses, a `lib/theme/` or `lib/design_system/` directory, or a separate
design-system package. Record `design_system.tokens_path`. If the app hardcodes colors throughout,
record `design_system.source: none` and note it — that is the single highest-value thing to fix
before any Figma work.

### 5. Check the verification surfaces

- **Widgetbook**: present? which version? is `widgetbook_cli` wired into CI (`cloud build push`)?
- **Maestro**: `.maestro/` flows? is the Maestro MCP server reachable this session? is there a
  runnable `example/` app for it to drive?

Both fields are honest booleans. If Maestro isn't installed, `maestro.present: false` — and Gate 3
will report SKIPPED rather than pretending.

### 6. Write the profile

Write `.flutteryard/profile.md` following `${CLAUDE_PLUGIN_ROOT}/shared/profile.schema.md` exactly —
one `yaml` block, then free-form Notes.

Two rules:

- **Preserve `deviations` and Notes** if the file already exists. They are the user's words, not yours.
- **Ask before recording a deviation.** If the project does something that contradicts a FlutterYard
  default, surface it once and let the user decide whether it's a deviation to respect or a problem
  to fix. Don't quietly enshrine a bug as a convention.

### 7. Report

Tell the user what you found, in this shape — with anything genuinely surprising called out:

```
Flutter 3.35.2 (fvm-pinned) · feature-first · riverpod + go_router · freezed
Widgetbook v3, 41 use-cases, Cloud configured
Design tokens: lib/theme (3 ThemeExtensions) — Figma file not linked yet
Tests: 142 pass, 61% coverage · goldens via alchemist · no integration_test
Maestro: installed, no flows yet
Baseline: analyze clean

⚠ 12 widgets under lib/features/checkout have no use-case — Gate 1 blind spot.
⚠ auth/ uses setState while the rest uses riverpod — mixed. Deviation, or cleanup?
```

## Verification gate

Gate 0 only. Then: **re-running `onboard` must produce the same profile** (modulo `generated:`).
If a second run disagrees with the first, a field was guessed rather than detected — fix it.
