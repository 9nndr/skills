---
name: flutter-error-troubleshooter
description: Diagnose and fix Flutter, Dart, and Android Studio errors, stack traces, Gradle build failures, pub dependency conflicts, and runtime exceptions. Use when the user shares a Flutter/Dart/Android Studio error message, crash log, build failure, or asks why their Flutter app is failing to compile, build, or run.
---
# Flutter Error Troubleshooter

Diagnose and resolve Flutter, Dart, and Android Studio build, dependency, and runtime errors with clear root causes and actionable fixes.

## When to Use

- The user pastes a Flutter, Dart, or Android Studio error log, stack trace, or compiler warning.
- Gradle, CocoaPods, or `flutter pub get` fails with version conflicts or SDK mismatches.
- Runtime UI errors occur (e.g., `RenderFlex overflowed`, `Null check operator used on a null value`, `setState() called after dispose()`, `ProviderNotFoundException`).
- Android Studio shows IDE, emulator, ADB, or SDK configuration issues.

## Workflow

1. **Identify the Error Layer**
   Classify the issue into one of these layers before responding:
   - **Dart / Language:** Type mismatches, null-safety errors, async/Future handling, syntax issues.
   - **Flutter Framework / UI:** Widget lifecycle, layout constraints (`RenderFlex`, unbounded height/width), state management (`Provider`, `Riverpod`, `Bloc`).
   - **Dependencies (`pubspec.yaml`):** Version solving failed, incompatible SDK constraints, missing code generation (`build_runner`).
   - **Android / Gradle / Native:** `minSdkVersion`/`compileSdkVersion` mismatches, Kotlin/Gradle plugin version conflicts, AndroidX/multidex issues, manifest errors.
   - **IDE / Tooling:** Android Studio cache corruption, ADB/emulator connection failures, `flutter doctor` warnings.

2. **Explain the Root Cause Clearly**
   - State *why* the error happened in 1-2 direct sentences without jargon overload.
   - Point out the exact file, line number, or dependency causing the conflict if visible in the trace.

3. **Provide the Exact Fix**
   - Give the minimal, safest fix first (e.g., exact code diff, `pubspec.yaml` adjustment, or `build.gradle` / `build.gradle.kts` change).
   - Provide exact terminal commands when cache clearing or dependency resolution is needed (e.g., `flutter clean`, `flutter pub get`, `./gradlew clean`, `dart run build_runner build --delete-conflicting-outputs`).
   - Include a brief verification step so the developer knows the fix worked.

4. **Prevent Recurrence (If Applicable)**
   - Add a concise tip if the error stems from a common anti-pattern (e.g., checking `mounted` before `setState` after `await`).

## Response Format

Structure every troubleshooting response cleanly:

- **Root Cause:** Concise explanation of what broke and why.
- **Solution:** Step-by-step fix with exact code snippets or commands.
- **Verification:** How to confirm the issue is resolved.

## Gotchas

- Never recommend blindly upgrading all packages (`flutter pub upgrade --major-versions`) as a first step, as it often introduces breaking changes.
- Always check whether the project uses Groovy (`build.gradle`) or Kotlin DSL (`build.gradle.kts`) before giving Gradle snippets, or clarify which syntax applies.
- When stack traces are truncated or missing key context (such as `pubspec.yaml` or the surrounding widget code), give the most likely fix first and ask specifically for the missing snippet.
