---
name: flutter-flavors-cicd
description: >
  Use this skill when configuring multi-environment flavors (dev, staging, prod), build variants,
  environment variables via --dart-define-from-file, entry points, app bundle signing,
  and GitHub Actions CI/CD pipelines in Flutter projects for Android and iOS.
---

# Flutter Flavors, Environment Config & CI/CD — Development Skill

## Purpose

This skill defines standard conventions and configurations for multi-environment flavor management (`dev`, `staging`, `prod`), compile-time environment configuration (`--dart-define-from-file`), build variants in Android (Gradle Kotlin DSL) and iOS (Xcode Schemes), and automated GitHub Actions CI/CD pipelines.

Follow these instructions whenever setting up new Flutter environments, configuring build automation, adding CI test runners, or generating release artifacts for Google Play Store and Apple App Store.

---

## 1. Multi-Environment Architecture & Layout

Organize environment-specific JSON configuration files under `config/` and entry points under `lib/`.

```text
config/
├── env_dev.json
├── env_staging.json
└── env_prod.json

lib/
├── main_dev.dart
├── main_staging.dart
├── main_prod.dart
└── app.dart

android/app/build.gradle.kts
ios/Runner.xcodeproj
.github/workflows/ci.yml
```

---

## 2. Environment Configuration via `--dart-define-from-file`

Never hardcode base URLs or environment-specific feature flags in Dart code. Use JSON files under `config/` passed via `--dart-define-from-file`.

### 1. JSON Environment Files (`config/env_dev.json`)

```json
{
  "ENVIRONMENT": "dev",
  "API_BASE_URL": "https://api-dev.example.com/v1",
  "ENABLE_ANALYTICS": false,
  "ENABLE_LOGGING": true
}
```

#### `config/env_prod.json`

```json
{
  "ENVIRONMENT": "prod",
  "API_BASE_URL": "https://api.example.com/v1",
  "ENABLE_ANALYTICS": true,
  "ENABLE_LOGGING": false
}
```

> **IMPORTANT**: Add sensitive secrets inside `.gitignore` or create `.example.json` templates for repository check-in.

### 2. Strongly-Typed Environment Class (`lib/core/config/app_env.dart`)

```dart
abstract class AppEnv {
  static const environment = String.fromEnvironment(
    'ENVIRONMENT',
    defaultValue: 'dev',
  );

  static const apiBaseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'https://api-dev.example.com/v1',
  );

  static const enableAnalytics = bool.fromEnvironment(
    'ENABLE_ANALYTICS',
    defaultValue: false,
  );

  static const enableLogging = bool.fromEnvironment(
    'ENABLE_LOGGING',
    defaultValue: true,
  );

  static bool get isDev => environment == 'dev';
  static bool get isStaging => environment == 'staging';
  static bool get isProd => environment == 'prod';
}
```

---

## 3. Dedicated Flavor Entry Points

Use distinct entry point files (`main_dev.dart`, `main_staging.dart`, `main_prod.dart`) that call a shared bootstrap method.

### `lib/main_dev.dart`

```dart
import 'package:flutter/material.dart';
import 'app.dart';
import 'core/config/app_env.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  // Perform dev-specific initializations (e.g., debug logging)
  runApp(const MyApp());
}
```

### `lib/main_prod.dart`

```dart
import 'package:flutter/material.dart';
import 'app.dart';
import 'core/config/app_env.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  // Perform prod-specific initializations (e.g., Sentry/Crashlytics)
  runApp(const MyApp());
}
```

---

## 4. Android Flavor Setup (Gradle Kotlin DSL `build.gradle.kts`)

Configure flavor dimensions and product flavors inside `android/app/build.gradle.kts`.

### `android/app/build.gradle.kts`

```kotlin
android {
    namespace = "com.example.app"
    compileSdk = 34

    defaultConfig {
        applicationId = "com.example.app"
        minSdk = 24
        targetSdk = 34
        versionCode = 1
        versionName = "1.0.0"
    }

    flavorDimensions += "default"

    productFlavors {
        create("dev") {
            dimension = "default"
            applicationIdSuffix = ".dev"
            resValue("string", "app_name", "App Dev")
            manifestPlaceholders["appName"] = "App Dev"
        }
        create("staging") {
            dimension = "default"
            applicationIdSuffix = ".staging"
            resValue("string", "app_name", "App Staging")
            manifestPlaceholders["appName"] = "App Staging"
        }
        create("prod") {
            dimension = "default"
            resValue("string", "app_name", "App")
            manifestPlaceholders["appName"] = "App"
        }
    }
}
```

### `android/app/src/main/AndroidManifest.xml`

```xml
<application
    android:label="${appName}"
    android:icon="@mipmap/ic_launcher">
    <!-- Activity setup -->
</application>
```

---

## 5. iOS Flavor Setup (Xcode Schemes & Build Configurations)

### 1. Build Configurations

In Xcode, duplicate `Debug` and `Release` configurations for each flavor:
- `Debug-dev`, `Release-dev`
- `Debug-staging`, `Release-staging`
- `Debug-prod`, `Release-prod`

### 2. User-Defined Build Settings (`APP_DISPLAY_NAME` & `PRODUCT_BUNDLE_IDENTIFIER`)

Define custom build settings for each configuration:

| Configuration | `PRODUCT_BUNDLE_IDENTIFIER` | `APP_DISPLAY_NAME` |
|---|---|---|
| `Debug-dev` / `Release-dev` | `com.example.app.dev` | `App Dev` |
| `Debug-staging` / `Release-staging` | `com.example.app.staging` | `App Staging` |
| `Debug-prod` / `Release-prod` | `com.example.app` | `App` |

### 3. `Info.plist` Configuration

Update `ios/Runner/Info.plist`:

```xml
<key>CFBundleDisplayName</key>
<string>$(APP_DISPLAY_NAME)</string>
<key>CFBundleIdentifier</key>
<string>$(PRODUCT_BUNDLE_IDENTIFIER)</string>
```

---

## 6. Local Execution Commands

Execute flavor builds locally using `--flavor` and `--dart-define-from-file`:

```bash
# Run Dev Flavor
flutter run --flavor dev -t lib/main_dev.dart --dart-define-from-file=config/env_dev.json

# Run Staging Flavor
flutter run --flavor staging -t lib/main_staging.dart --dart-define-from-file=config/env_staging.json

# Run Prod Flavor
flutter run --flavor prod -t lib/main_prod.dart --dart-define-from-file=config/env_prod.json
```

---

## 7. GitHub Actions CI Workflow (`.github/workflows/ci.yml`)

Set up automated code quality checks (formatting, analysis, unit tests) on pull requests.

```yaml
name: Continuous Integration

on:
  pull_request:
    branches: [ main, develop ]
  push:
    branches: [ main, develop ]

jobs:
  analyze_and_test:
    name: Lint, Analyze & Test
    runs-on: ubuntu-latest

    steps:
      - name: Checkout Code
        uses: actions/checkout@v4

      - name: Set up Java
        uses: actions/setup-java@v4
        with:
          distribution: 'temurin'
          java-version: '17'

      - name: Set up Flutter
        uses: subosito/flutter-action@v2
        with:
          channel: 'stable'
          cache: true

      - name: Install Dependencies
        run: flutter pub get

      - name: Check Formatting
        run: dart format --set-exit-if-changed .

      - name: Run Static Analysis
        run: flutter analyze

      - name: Run Unit & Widget Tests
        run: flutter test --coverage

  build_dev_apk:
    name: Build Dev APK
    needs: analyze_and_test
    runs-on: ubuntu-latest

    steps:
      - name: Checkout Code
        uses: actions/checkout@v4

      - name: Set up Java
        uses: actions/setup-java@v4
        with:
          distribution: 'temurin'
          java-version: '17'

      - name: Set up Flutter
        uses: subosito/flutter-action@v2
        with:
          channel: 'stable'

      - name: Install Dependencies
        run: flutter pub get

      - name: Build Dev APK
        run: |
          flutter build apk \
            --flavor dev \
            -t lib/main_dev.dart \
            --dart-define-from-file=config/env_dev.json
```

---

## 8. Store Release Build Commands & Pre-Release Checklist

### Google Play Store Build (Android App Bundle - AAB)

```bash
flutter build appbundle \
  --flavor prod \
  -t lib/main_prod.dart \
  --dart-define-from-file=config/env_prod.json \
  --obfuscate \
  --split-debug-info=build/app/outputs/symbols
```

### Apple App Store Build (iOS IPA)

```bash
flutter build ipa \
  --flavor prod \
  -t lib/main_prod.dart \
  --dart-define-from-file=config/env_prod.json \
  --obfuscate \
  --split-debug-info=build/ios/symbol_keys
```

### Pre-Release Verification Checklist

- [ ] `version` in `pubspec.yaml` updated (e.g. `1.2.0+15`).
- [ ] Production JSON config (`config/env_prod.json`) points to live production API endpoints.
- [ ] Android release signing key configured in `android/key.properties`.
- [ ] iOS App Store distribution certificate and provisioning profile matched in Xcode.
- [ ] Debug logging and mock data disabled.
- [ ] Dart symbol obfuscation flags (`--obfuscate --split-debug-info`) included in release build command.
- [ ] All CI steps (`dart format`, `flutter analyze`, `flutter test`) passing green.
