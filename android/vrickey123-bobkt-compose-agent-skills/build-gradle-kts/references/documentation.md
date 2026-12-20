# Gradle Build Scripts & Version Catalog (Infrastructure)

Standardized project build script templates and Version Catalog configurations for Android Jetpack Compose multi-module applications.

## Component Overview

| Attribute | Specification |
|:---|:---|
| **Layer & Scope** | Core Infrastructure / Build Systems (`gradle/libs.versions.toml`, `build.gradle.kts`, `app/build.gradle.kts`) |
| **Primary API** | Gradle Kotlin DSL (`build.gradle.kts`) + TOML Version Catalog (`libs.versions.toml`) |
| **Key Collaborators** | Android Gradle Plugin (AGP), Dagger Hilt, Jetpack Compose, Kotlin Plugins |

## Public API & Configuration Contracts

| File / Component | Target Path | Description |
|:---|:---|:---|
| **`libs.versions.toml`** | `gradle/libs.versions.toml` | Version Catalog declaring version reference variables, library dependencies, and plugin IDs. |
| **`build.gradle.kts` (Root)** | `build.gradle.kts` | Root project build file declaring top-level plugin classpaths with `apply false`. |
| **`app/build.gradle.kts`** | `app/build.gradle.kts` | App module build file configuring Android SDK settings, compile options, Compose, and Hilt. |

## Implementation Patterns & Templates

- [libs_versions_toml_template.md](../assets/libs_versions_toml_template.md) - Version Catalog configuration template.
- [app_build_gradle_kts_template.md](../assets/app_build_gradle_kts_template.md) - App-level `build.gradle.kts` configuration template.
- [project_build_gradle_kts_template.md](../assets/project_build_gradle_kts_template.md) - Root `build.gradle.kts` plugin declaration template.

## Documentation Web Links

- [Android Gradle Plugin Release Notes](https://developer.android.com/build/releases/gradle-plugin)
- [Gradle Version Catalogs Documentation](https://docs.gradle.org/current/userguide/platforms.html)
