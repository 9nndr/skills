---
name: build-gradle-kts
description: Project build script templates and Version Catalog configurations (libs.versions.toml, root build.gradle.kts, app/build.gradle.kts) for Android Jetpack Compose projects.
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-09-15'
  keywords:
  - Gradle
  - build.gradle.kts
  - libs.versions.toml
  - Version Catalog
  - Dagger Hilt
  - Jetpack Compose
---

# Build: Gradle Build Scripts & Version Catalog

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| Version Catalog (`libs.versions.toml`) | Centralized dependency management for versions, libraries, and plugins across all Gradle modules. |
| Root `build.gradle.kts` | Top-level build script declaring common plugins with `apply false` to avoid subproject resolution errors. |
| Application `build.gradle.kts` | App-level build script configuring `android { ... }` SDK targets, Compose, Hilt, and dependencies. |
| Version Lookup & Fallback | Dynamic lookup of latest stable dependencies with automatic fallback to last known cross-compatible versions. |

## Core Rules & Guardrails
1. **Dynamic Version Lookup**: On project creation or dependency scaffolding, check for the latest stable versions of dependencies and plugins (AGP, Kotlin, KSP, Dagger Hilt, Compose BOM, Coroutines, AndroidX).
2. **Conflict Resolution & Fallback**: If version conflicts or toolchain incompatibilities arise (e.g. AGP/Kotlin compiler mismatches, KSP plugin version skew, or Hilt variant API errors), fallback to the last known cross-compatible version set defined in `libs_versions_toml_template.md`.
3. **Version Catalog Alignment**: All module dependencies must reference `libs.versions.toml` library and plugin aliases rather than hardcoding version strings in `build.gradle.kts`.
4. **Plugin Classpath Isolation**: Root `build.gradle.kts` must declare subproject plugins with `apply false`.
5. **Target Compatibility**: Align Java compatibility (`JavaVersion.VERSION_11` / `JavaVersion.VERSION_17`) and SDK versions (`compileSdk`, `targetSdk`, `minSdk`).
6. **Hilt & Compose Wiring**: Enable `compose = true` in `buildFeatures` and configure `hilt.compiler` / `hilt.android`.
7. **Namespace & Package Naming Convention**: Fallback to `com.example.fooapp` for greenfield template fallbacks (`namespace = "com.example.fooapp"`). When an `:app` module exists or the user specifies a company and app name (e.g. `com.<company>.<appname>`), derive all feature and core module namespaces under that root domain: `com.<company>.<appname>.core.<module>` and `com.<company>.<appname>.feature.<feature>.<layer>`.

## Cross-Compatible Version Fallback Matrix

When version lookup encounters conflicts or resolution failures, use the verified baseline:

| Catalog Variable | Artifact / Plugin ID | Fallback Version |
| :--- | :--- | :--- |
| `agp` | `com.android.application` / `com.android.library` | `9.5.3` |
| `kotlin` | `org.jetbrains.kotlin.android` / `org.jetbrains.kotlin.plugin.compose` | `2.4.21` |
| `coreKtx` | `androidx.core:core-ktx` | `1.19.1` |
| `composeBom` | `androidx.compose:compose-bom` | `2026.11.01` |
| `hilt` | `com.google.dagger:hilt-android` | `2.60.1` |
| `hiltNavigationCompose` | `androidx.hilt:hilt-navigation-compose` | `1.4.0` |
| `coroutines` | `org.jetbrains.kotlinx:kotlinx-coroutines-android` | `1.11.0` |
| `kotlinxDatetime` | `org.jetbrains.kotlinx:kotlinx-datetime` | `0.8.0` |
| `lifecycleRuntimeKtx` | `androidx.lifecycle:lifecycle-runtime-ktx` | `2.11.1` |
| `activityCompose` | `androidx.activity:activity-compose` | `1.13.0` |

## Code Templates & Assets
- [libs_versions_toml_template.md](assets/libs_versions_toml_template.md): Version catalog template with dependencies, versions, and plugins.
- [app_build_gradle_kts_template.md](assets/app_build_gradle_kts_template.md): App-level `build.gradle.kts` template with Compose and Hilt dependencies.
- [project_build_gradle_kts_template.md](assets/project_build_gradle_kts_template.md): Root `build.gradle.kts` template for plugin classpath declarations.

## References
- [Gradle Reference Documentation](references/documentation.md)
- [Android Gradle Plugin Release Notes](https://developer.android.com/build/releases/gradle-plugin)

## Trigger Phrases
- "build.gradle.kts", "libs.versions.toml", "Version Catalog"
- "app build.gradle.kts", "root build.gradle.kts", "project build script"
