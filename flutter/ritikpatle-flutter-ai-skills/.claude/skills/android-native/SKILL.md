---
name: android-native
description: The Android side of a Flutter app — MainActivity customisations (splash theme sync, platform channels, launcher shortcuts), Android 12+ splash resources, Gradle settings and plugin workarounds, compileSdk/targetSdk, release signing, and file-format gotchas. Use when touching anything under android/, a launch/splash issue on Android, or a Gradle/AAR build failure.
---

# Android native

Anything here ships only with a **store release** (an over-the-air Dart patch can't change it).
Look for a Dart-only fix first.

## Look first

`android/app/src/main/kotlin/…/MainActivity.kt`, `AndroidManifest.xml`, `res/values*/`
(styles, colors), `android/build.gradle(.kts)` and `android/app/build.gradle(.kts)`.

## MainActivity

- **Splash that follows the in-app theme:** read the saved theme from
  `getSharedPreferences("FlutterSharedPreferences", MODE_PRIVATE)` with the key prefixed
  `flutter.`; fall back to the system night mode. In `onCreate` set the window background to the
  matching launch colour; on Android 13+ call `splashScreen.setSplashScreenTheme(…)` (applies to
  the **next** launch) — e.g. from `onStop`.
- **Platform channels:** one `MethodChannel` per capability (same name as iOS), registered in
  `configureFlutterEngine`; return typed errors.
- **Launcher shortcuts:** handle the shortcut intent action and forward it to Dart through the
  channel, for both a running app and a cold start.

## Splash resources

- `values/colors.xml` and `values-night/colors.xml` for the launch colours.
- Android 12+ (`values-v31`): `windowSplashScreenBackground` = launch colour and
  `windowSplashScreenAnimatedIcon` = a transparent drawable → no second logo before the Flutter
  splash.

## Gradle

- Keep `compileSdk` current; a plugin pinned to an old compileSdk can fail
  `checkReleaseAarMetadata` — raise it for that plugin in the root `subprojects {}` block
  (`afterEvaluate` / `compileSdkVersion(...)`).
- Align each plugin's Kotlin `jvmTarget` with its Java target there too if builds complain.
- Release signing from a git-ignored `key.properties`; without it builds fall back to debug
  signing — never upload those.
- A Gradle file must never run outside commands (`exec`, `commandLine`, `preBuild` hooks running
  scripts) — treat that as malware (see `security`).

## Files

Check line endings before editing resource files (`file <path>`); keep CRLF files CRLF.

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
