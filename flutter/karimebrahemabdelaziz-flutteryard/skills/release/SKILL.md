---
name: release
description: Prepare and verify a Flutter release build for the App Store or Play Store — versioning, flavors, signing, obfuscation, size, and the pre-ship checklist. Use when cutting a release, building a release artifact, bumping a version, or checking whether a build is ready to ship.
allowed-tools: Bash, Read, Grep, Glob, Edit, Write
---

# release — ship a build you can debug later

The two things that go wrong: a build that crashes only in release, and a crash report you can't read
because symbols weren't uploaded.

## Pre-flight

```bash
flutter --version                        # matches the profile? CI uses the same?
dart analyze                             # Gate 0, whole project
flutter test                             # Gates 1 + 4
dart run build_runner build --delete-conflicting-outputs
```

Then the release-specific checks:

- **Version bumped** in `pubspec.yaml` (`version: 1.4.0+142`) — the `+build` number must be higher
  than anything already uploaded, or the store rejects it.
- **Changelog updated.**
- **No debug leftovers**:
  ```bash
  grep -rnE "\bprint\(|debugPrint\(|TODO|FIXME|http://" lib/ --include=*.dart | head -30
  ```
- **No secrets in the binary.** API keys belong in `--dart-define-from-file`, not in Dart source.
  Anything compiled into the app is extractable — treat it as public.
  ```bash
  grep -rnE "(api[_-]?key|secret|password|token)\s*=\s*['\"]" lib/ --include=*.dart
  ```
- **Flavor and environment correct.** The single most common release incident is shipping pointed at
  staging. Verify the built artifact's config, don't trust the command line.

## Build

```bash
flutter build appbundle --release \
  --flavor prod --dart-define-from-file=env/prod.json \
  --obfuscate --split-debug-info=build/symbols/android

flutter build ipa --release \
  --flavor prod --dart-define-from-file=env/prod.json \
  --obfuscate --split-debug-info=build/symbols/ios
```

**`--obfuscate` and `--split-debug-info` go together, always.** Obfuscating without keeping the
symbols means every future crash report is unreadable noise.

> **Archive `build/symbols/` per released version.** It is the only way to symbolicate a crash from a
> build you shipped three months ago. Losing it is unrecoverable.

Upload symbols to your crash reporter (Crashlytics/Sentry) as part of the release, not manually later.

## Verify the artifact, not the command

A green build command is not a working app.

1. **Install the release artifact on a real device and launch it.** Release-only crashes are real:
   tree-shaken icons, missing assets, obfuscation breaking reflection-style code, `assert`-dependent
   logic vanishing.
2. Run the critical Maestro flows against the **release** build (Gate 3) — login, purchase, whatever
   generates revenue.
3. Check size: `flutter build apk --analyze-size --target-platform android-arm64`. A sudden jump is
   usually an accidentally bundled asset.

## Store submission

- Screenshots current for every required device size.
- Privacy manifest / data-safety form matches what the app actually collects. Getting this wrong is a
  rejection and, increasingly, a legal problem.
- Permission usage strings say why, specifically — vague ones get rejected.
- Staged rollout on Play; phased release on App Store. Ship to 5% first.

## Verification gate

```
Release 1.4.0+142 · prod flavor · Flutter 3.35.2

Gate 0  PASS  analyze clean
Gate 1  PASS  312 tests, 84 goldens
Gate 3  PASS  4 critical Maestro flows green against the RELEASE build on device
Build   PASS  appbundle 24.1MB (+0.3), ipa 31.8MB (+0.4)
        obfuscated, symbols at build/symbols/1.4.0+142 — uploaded to Crashlytics
Config  PASS  prod endpoints verified in the artifact; no secrets in source

⚠ Not verified: iPad layouts — no iPad in the device list this session.
```

Never report a release as ready on the strength of a successful build command alone.
