---
name: rn-debug-build-failures
description: Diagnose and fix React Native / Android Gradle build failures fast — native module linking, pod/gradle sync, duplicate classes, network-timeout AAR downloads, and new-architecture mismatches. Use when an RN build fails and the error is cryptic.
---

# Debugging React Native Build Failures

RN build errors are famously noisy. This skill is a decision tree: match the symptom, apply the known fix, stop guessing.

## First move: get the real error

Gradle buries the root cause. Always re-run with:

```bash
cd android && ./gradlew assembleDebug --stacktrace --info 2>&1 | tail -80
```

The actual failure is usually 40–60 lines above the final `BUILD FAILED`, not at the bottom.

## Decision tree

### "Could not resolve" / download hangs on a huge AAR
Native deps ship prebuilt AARs; the network drops the big ones.
→ Set up a **`mavenLocal()` init-script** so Gradle resolves from the local maven cache instead of re-downloading on every clean build. This single fix kills most flaky CI/offline failures.

### `Duplicate class ... found in modules`
Two dependencies pull the same transitive native library.
→ Find the clash: `./gradlew app:dependencies | grep <class>`, then `exclude group:` on the loser or pin a `resolutionStrategy`.

### Native module "not found" at runtime, builds fine
Autolinking didn't register it.
→ `npx react-native config` to confirm it's listed; for iOS `cd ios && pod install`; clean metro cache `npx react-native start --reset-cache`.

### New Architecture (Fabric/TurboModules) errors
A dependency isn't new-arch ready, or `newArchEnabled` is half-set.
→ Confirm `newArchEnabled=true` in `android/gradle.properties` AND the lib supports it. If not, pin the lib or disable new arch until it's compatible.

### iOS pod install explodes
→ `cd ios && pod deintegrate && pod install --repo-update`. For Apple Silicon, check `arch -x86_64` only if a pod lacks an arm64 slice.

## The reset ladder (apply in order, stop when it works)

1. `npx react-native start --reset-cache`
2. `cd android && ./gradlew clean`
3. `rm -rf node_modules && npm install` (or yarn/pnpm)
4. `rm -rf android/.gradle android/app/build`
5. iOS: `pod deintegrate && pod install`
6. Nuke global gradle cache **only** as last resort: `rm -rf ~/.gradle/caches`

## Rule
Change **one** thing, rebuild, read the new error. Shotgun-fixing RN builds wastes hours and hides the real cause.
