# Multi-Module Project Structure (Architecture)

The multi-module project structure enforces the six-layer mobile system design across Android `app` and `library` modules. 

In addition to enforcing a separation of concerns; benefits include faster build times and large team organizational scale (see [Return Zero Modularization](https://returnzero.dev/study/mobile/design/android-app-template#dd6)).

The module structure follows a "by-the-book" clean architecture that separates
ui, data, and domain into `foo`, `foo-data`, and `foo-api` modules. The
`foo-data` module depends on the `foo-api` domain module. See [Now In Android discussion 1273 ](https://github.com/android/nowinandroid/discussions/1273).

| System Layer                         | Client Layer | Module                 | Examples                                                                                        |
|--------------------------------------|--------------|------------------------|-------------------------------------------------------------------------------------------------|
| Client Presentation & Business Logic | UI           | `:app`                 | `AppNav`                                                                                        |
| Client Presentation & Business Logic | UI           | `:feature:foo`         | `FooListScreen`, `FooListViewModel`                                                             |
| Client Presentation & Business Logic | Data         | `:feature:foo-data`    | `OfflineFirstFooItemsRepository`, `NetworkItem`-`FooItem` DTO mappers, Hilt                     |
| Client Presentation & Business Logic | Domain       | `:feature:foo-api`     | `FooItem` model, `FooItemRepository` interface, `GetFooItemUseCase`                               |
| Client Presentation & Business Logic | UI           | `:feature:detail`      | `FooDetailScreen`, `FooDetailViewModel`                                                         |
| Client Presentation & Business Logic | Data         | `:feature:detail-data` | `OfflineFirstFooDetailRepository` (pattern 2), `NetworkDetail`-`FooDetail` DTO mappers (pattern 2), Hil |
| Client Presentation & Business Logic | Domain       | `:feature:detail-api`  | `FooDetailRepository` (pattern 2), `GetDetailUseCase`                                           |
| Core/Common Platform Infrastructure  | Network      | `:core:network`        | `RemoteDataSource` (OkHttp, Retrofit)                                                           |
| Core/Common Platform Infrastructure  | Database     | `:core:database`       | `AppDatabase` (Room database), `DAO`s, `FooItemEntity`, `FooDetailEntity`                      |
| Core/Common Platform Infrastructure  | Concurrency  | `:core:concurrency`    | `CoroutinesHiltModule` (`@IoDispatcher`, `@DefaultDispatcher`, `@ApplicationScope`)              |
| Core/Common Platform Infrastructure  | Common       | `:core:design-system`   | Compose theme, design tokens                                                                    |
| Core/Common Platform Infrastructure  | Common       | `:core:ui`             | Shared Compose UI component library                                                             |
| Core/Common Platform Infrastructure  | Common       | `:core:utils`          | utilities, extensions                                                                           |


## Component Overview

| Attribute | Specification |
|:---|:---|
| **Layer & Scope** | Architecture / Modularization (`:app`, `:feature:*:api`, `:feature:*:data`, `:feature:*`, `:core:*`) |
| **Primary API** | Feature Triads (`:api`, `:data`, UI) + Leaf `:core:*` modules with ABI isolation |
| **Key Collaborators** | `:feature:foo-list-api`, `:feature:foo-detail-api`, `:core:network`, `:core:database`, `:core:concurrency`, `:core:ui`, `:core:utils` |

## Public API & Dependency Boundaries

| Module Classification | Permitted Dependencies | Forbidden Dependencies | Exposed Interface / ABI Scope | Description |
|:---|:---|:---|:---|:---|
| **`:feature:*-api`** | Leaf models, pure Kotlin standard library (`:core:utils` domain-safe only) | Any UI, Room, Retrofit, Android framework, or sibling `-data`/UI modules | Domain models, Repository interfaces, Use cases | Pure Kotlin contract interface for inter-feature consumption and compiler caching. |
| **`:feature:*-data`** | Own `:feature:*-api`, `:core:network`, `:core:database`, `:core:utils` | Sibling feature UI or `-data` modules, upper-layer UI modules | Repository implementations, Room DAOs, Retrofit services, Hilt bindings | Internal data storage, caching logic, wire mappers, and dependency injection wiring. |
| **`:feature:*` (UI)** | Own `:feature:*-api`, own `:feature:*-data` (via runtime/implementation), `:core:ui`, `:core:design-system` | Direct calls to internal APIs of other features | Jetpack Compose screens, ViewModels, UI State, Navigation destinations | User interface presentation, state hoisting, and user interaction handling. |
| **`:core:*`** | Other independent `:core:*` modules (`:core:database` may depend on `:core:utils`) | Any `:feature:*` or `:app` module | Shared utilities, network clients, database schemas (`AppDatabase`), design tokens, UI widgets | Reusable horizontal infrastructure and design system components. |
| **`:app`** | All `:feature:*`, `:feature:*-data`, and `:core:*` modules | None (top of the dependency DAG) | Application entrypoint (`Application`, `MainActivity`, NavHost assembly) | Root assembly module configuring Hilt dependency graphs and application lifecycle. |

## Feature Triad Architecture

Following clean architecture modularization principles, each user feature is organized into a triad of feature modules:
- **`:feature:foo-list`** (UI): ViewModels, Compose screens, state hoisting.
- **`:feature:foo-data`** (Data): Repository implementations, Room/Retrofit mappers, and Hilt DI wiring.
- **`:feature:foo-api`** (Contract): Domain models (`FooItem`), repository interfaces (`FooItemsRepository`), and pure Kotlin use cases.

Cross-feature communication routes strictly through the target's `-api` module. Direct dependencies between feature implementation modules (`:feature:foo-detail` $\rightarrow$ `:feature:foo-list`) are strictly forbidden.

### List vs Detail Model Consumption Patterns

1. **Pattern 1: Shared `FooItem` Model (Return Zero Default)**:
   - Uses `arch-multi-module-project-structure/assets/MultiModuleProjectStructureTemplate_Pattern1_Shared-FooItemsRepository.md`.
   - _Pattern 1: List Prompt_: `Scaffold a new 'Article' feature with bobkt templates.`
     - Scaffolds standard list feature where `:feature:foo-list` consumes `FooItem` metadata from `:feature:foo-list-api`.
   - _Pattern 1: Detail Prompt_: `Scaffold a new 'Article Detail' feature with bobkt templates.`
     - Scaffolds standard detail feature where `:feature:foo-detail` consumes `FooItem` metadata from `:feature:foo-list-api` via a shared `FooItemsRepository`.
2. **Pattern 2: Separate Detail Model (vrickey123 Explicit Opt-In)**:
   - Uses `arch-multi-module-project-structure/assets/MultiModuleProjectStructureTemplate_Pattern2_Separate-FooDetailItemsRepository.md`.
   - Rich polymorphic content via `FooDetail` and `DetailInsetItem` sealed hierarchies, separate `FooDetailRepository`, and Room `FooDetailEntityDao`.
   - _Pattern 2: Detail Prompt_: `Scaffold a new 'Article' detail feature using a detail item model with bobkt templates.`

## Comparison of Approaches & Tradeoffs

| Architecture Pattern | Literature Citations | Model Location & Scope | Compilation / Invalidation | Tradeoffs |
|:---|:---|:---|:---|:---|
| **Return Zero (Canonical Triad)** | Return Zero DD6, Robert C. Martin (*Clean Architecture*, 2017) | Feature API module (`:feature:foo-api`) | **Isolated**: Modifying an entity only rebuilds the owning feature and direct consumers. | Strict domain purity and maximized build cache; higher module count. |
| **Core/Common Model** | Google (*Guide to Modularization*), Martin Fowler (*EIP*, 2003) | Centralized leaf module (`:core:model`) | **Broad**: Modifying any entity invalidates all feature and data modules. | Simple setup and zero cross-feature API overhead; recompilation cascade risk. |
| **Monolithic Layered Domain** | Buschmann et al. (*POSA 1*, 1996), Mark Richards (*SAP*, 2015) | Single application-wide `:domain` module | **Global**: Any entity change triggers a complete application recompile. | Familiar 3-tier structure; severe CI/CD compilation bottleneck at scale. |

## Architectural Rules & Guardrails

1. **Triad Feature Isolation**: Every feature MUST be structured into UI (`:feature:foo-list` or `:feature:foo-detail`), Data (`:feature:foo-data`), and API (`:feature:foo-api`).
2. **Strict ABI Isolation**: Direct cross-feature dependencies between UI or data modules are strictly forbidden. All cross-feature communications MUST route through `:feature:*-api`.
3. **Downward-Only Dependency Flow**: Modules may only depend downwards. Core modules MUST NEVER depend on feature modules.
4. **Pure Kotlin API Modules**: `:feature:*-api` modules MUST NOT import Android framework dependencies, Jetpack Compose, Room, or Retrofit.
5. **Inverted Repository Binding**: Repository interfaces defined in `:feature:*-api` MUST be implemented in `:feature:*-data` and bound via Hilt `@Binds` in `SingletonComponent`.
6. **Primitive Navigation Routing**: Navigation arguments across feature boundaries MUST be primitive identifiers (`itemId: String`) serialized via type-safe Kotlinx Serialization routes.
7. **Zero Circular Dependencies**: The Gradle module dependency graph MUST form a strict Directed Acyclic Graph (DAG).

## Anti-Patterns & Pitfalls

| Anti-Pattern | Why It Fails | Canonical Remediation |
|:---|:---|:---|
| **Direct Feature-to-Feature Coupling** (`:feature:foo-detail` -> `:feature:foo-list`) | Introduces tight coupling between presentation modules and risks circular dependency cycles. | Extract shared models and contracts to `:feature:foo-list-api` and depend solely on the API contract. |
| **Monolithic `:domain` Module** | Causes a massive recompilation cascade across all modules whenever any entity or use case changes. | Distribute domain models and contracts into fine-grained `:feature:*-api` modules per bounded context. |
| **Android Framework Leakage in API Modules** | Pollutes domain purity, impedes fast JVM unit testing, and breaks modular isolation. | Keep `:feature:*-api` pure Kotlin (`jvm`) or strictly free of `android.*` packages. |
| **Core Module Dumping Ground** (`:core:common`) | Unstructured grab-bag modules accumulate high coupling and cause excessive recompilation. | Break core into focused functional leaf modules (`:core:network`, `:core:database`, `:core:concurrency`, `:core:ui`, `:core:utils`). |
| **Passing Complex Entities in Navigation** | Passing Parcelable / serialized object graphs causes `TransactionTooLargeException` and state staleness. | Pass only primitive IDs (`itemId: String`) and observe the authoritative entity from the repository via ViewModel. |

## Implementation Patterns & Templates

- [MultiModuleProjectStructureTemplate_Pattern1_Shared-FooItemsRepository.md](../assets/MultiModuleProjectStructureTemplate_Pattern1_Shared-FooItemsRepository.md) - Pattern 1 template with shared `FooItem` in `:feature:foo-list-api`.
- [MultiModuleProjectStructureTemplate_Pattern2_Separate-FooDetailItemsRepository.md](../assets/MultiModuleProjectStructureTemplate_Pattern2_Separate-FooDetailItemsRepository.md) - Pattern 2 template with rich `FooDetail` and heterogeneous polymorphic insets.
- [flowchart_clean_architecture_layers.md](../assets/flowchart_clean_architecture_layers.md) - Clean Architecture layers and dependency inversion flowchart.

## References

- [data-repository](../../data-repository/references/documentation.md) - Repository architecture, L1/L2 caching, and outbox mutator patterns.
- [domain-usecase](../../domain-usecase/references/documentation.md) - Domain use case design and pure Kotlin orchestration rules.
- [ui-screen](../../ui-screen/references/documentation.md) - Jetpack Compose screen implementation and state hoisting.
- [app-navigation](../../app-navigation/references/documentation.md) - Type-safe routing across multi-module boundaries.

## Documentation & Citations

- [Return Zero Android App Template DD6: Multi-Module Architecture](https://returnzero.dev/study/mobile/design/android-app-template#dd6)
- [Google Guide to Android App Modularization](https://developer.android.com/topic/modularization/patterns#core-modules)
- [Google Now in Android Clean Architecture Discussion #1273](https://github.com/android/nowinandroid/discussions/1273)
- [Google Now in Android Clean Architecture Experiment PR #1277](https://github.com/android/nowinandroid/pull/1277/changes)

## Gradle Configuration & Dependencies

Multi-module projects relying on Type-Safe Project Accessors (`projects.feature.*`, `projects.core.*`) require specific settings in `settings.gradle.kts`, root `build.gradle.kts`, and `gradle/libs.versions.toml`.

### 1. `settings.gradle.kts` (Type-Safe Project Accessors & Module Inclusions)

Enable the feature preview at the very top of `settings.gradle.kts` and include all platform core and feature subprojects:

```kotlin
enableFeaturePreview("TYPESAFE_PROJECT_ACCESSORS")

pluginManagement {
    repositories {
        google {
            content {
                includeGroupByRegex("com\\.android.*")
                includeGroupByRegex("com\\.google.*")
                includeGroupByRegex("androidx.*")
            }
        }
        mavenCentral()
        gradlePluginPortal()
    }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "App"
include(":app")

// Core Platform Modules
include(":core:concurrency")
include(":core:utils")
include(":core:network")
include(":core:database")
include(":core:outbox-dispatcher")
include(":core:ui")
include(":core:design-system")

// Feature Modules (Triad per feature)
include(":feature:article-api")
include(":feature:article-data")
include(":feature:article")
```

### 2. Root `build.gradle.kts` (Plugin Classpath Declarations)

The root build file must declare all subproject plugins with `apply false` so that the Kotlin DSL script compiler recognizes plugin DSL blocks across all subproject `build.gradle.kts` scripts without `unresolved reference: implementation` or unknown plugin errors:

```kotlin
// Top-level build file where you can add configuration options common to all sub-projects/modules.
plugins {
    alias(libs.plugins.android.application) apply false
    alias(libs.plugins.android.library) apply false
    alias(libs.plugins.kotlin.android) apply false
    alias(libs.plugins.kotlin.jvm) apply false
    alias(libs.plugins.kotlin.serialization) apply false
    alias(libs.plugins.compose) apply false
    alias(libs.plugins.hilt) apply false
    alias(libs.plugins.ksp) apply false
}
```

### 3. Version Catalog (`gradle/libs.versions.toml`)

```toml
[versions]
agp = "8.7.3"
kotlin = "2.0.21"
ksp = "2.0.21-1.0.28"
hilt = "2.51.1"
coroutines = "1.9.0"
datetime = "0.6.1"
serialization = "1.7.3"
coil = "2.7.0"
room = "2.6.1"
retrofit = "3.0.0"
okhttp = "4.12.0"
work = "2.10.0"
hiltWork = "1.2.0"
hiltNavigationCompose = "1.2.0"
coreKtx = "1.15.0"
lifecycle = "2.8.7"
composeBom = "2024.11.00"
junit = "4.13.2"
junitVersion = "1.2.1"
espressoCore = "3.6.1"
appcompat = "1.7.0"
material = "1.12.0"

[libraries]
androidx-core-ktx = { group = "androidx.core", name = "core-ktx", version.ref = "coreKtx" }
junit = { group = "junit", name = "junit", version.ref = "junit" }
androidx-junit = { group = "androidx.test.ext", name = "junit", version.ref = "junitVersion" }
androidx-espresso-core = { group = "androidx.test.espresso", name = "espresso-core", version.ref = "espressoCore" }
androidx-appcompat = { group = "androidx.appcompat", name = "appcompat", version.ref = "appcompat" }
material = { group = "com.google.android.material", name = "material", version.ref = "material" }

# Kotlin & Coroutines
kotlinx-coroutines-core = { group = "org.jetbrains.kotlinx", name = "kotlinx-coroutines-core", version.ref = "coroutines" }
kotlinx-coroutines-test = { group = "org.jetbrains.kotlinx", name = "kotlinx-coroutines-test", version.ref = "coroutines" }
kotlinx-datetime = { group = "org.jetbrains.kotlinx", name = "kotlinx-datetime", version.ref = "datetime" }
kotlinx-serialization-json = { group = "org.jetbrains.kotlinx", name = "kotlinx-serialization-json", version.ref = "serialization" }
javax-inject = { group = "javax.inject", name = "javax.inject", version = "1" }

# Compose & UI
androidx-compose-bom = { group = "androidx.compose", name = "compose-bom", version.ref = "composeBom" }
androidx-compose-material3 = { group = "androidx.compose.material3", name = "material3" }
androidx-compose-ui = { group = "androidx.compose.ui", name = "ui" }
androidx-compose-ui-tooling-preview = { group = "androidx.compose.ui", name = "ui-tooling-preview" }
androidx-lifecycle-viewmodel-compose = { group = "androidx.lifecycle", name = "lifecycle-viewmodel-compose", version.ref = "lifecycle" }
androidx-hilt-navigation-compose = { group = "androidx.hilt", name = "hilt-navigation-compose", version.ref = "hiltNavigationCompose" }
coil-compose = { group = "io.coil-kt", name = "coil-compose", version.ref = "coil" }

# Network
okhttp = { group = "com.squareup.okhttp3", name = "okhttp", version.ref = "okhttp" }
mockwebserver = { group = "com.squareup.okhttp3", name = "mockwebserver", version.ref = "okhttp" }
retrofit = { group = "com.squareup.retrofit2", name = "retrofit", version.ref = "retrofit" }
retrofit-converter-kotlinx-serialization = { group = "com.squareup.retrofit2", name = "converter-kotlinx-serialization", version.ref = "retrofit" }

# Database & Storage
androidx-room-runtime = { group = "androidx.room", name = "room-runtime", version.ref = "room" }
androidx-room-ktx = { group = "androidx.room", name = "room-ktx", version.ref = "room" }
androidx-room-compiler = { group = "androidx.room", name = "room-compiler", version.ref = "room" }

# WorkManager & Outbox
androidx-work-runtime-ktx = { group = "androidx.work", name = "work-runtime-ktx", version.ref = "work" }
androidx-hilt-work = { group = "androidx.hilt", name = "hilt-work", version.ref = "hiltWork" }
androidx-hilt-compiler = { group = "androidx.hilt", name = "hilt-compiler", version.ref = "hiltWork" }

# Hilt DI
hilt-android = { group = "com.google.dagger", name = "hilt-android", version.ref = "hilt" }
hilt-compiler = { group = "com.google.dagger", name = "hilt-compiler", version.ref = "hilt" }

[plugins]
android-application = { id = "com.android.application", version.ref = "agp" }
android-library = { id = "com.android.library", version.ref = "agp" }
kotlin-android = { id = "org.jetbrains.kotlin.android", version.ref = "kotlin" }
kotlin-jvm = { id = "org.jetbrains.kotlin.jvm", version.ref = "kotlin" }
kotlin-serialization = { id = "org.jetbrains.kotlin.plugin.serialization", version.ref = "kotlin" }
compose = { id = "org.jetbrains.kotlin.plugin.compose", version.ref = "kotlin" }
hilt = { id = "com.google.dagger.hilt.android", version.ref = "hilt" }
ksp = { id = "com.google.devtools.ksp", version.ref = "ksp" }
```

### 4. AGP 8 vs. AGP 9.x+ Plugin Architecture & Compatibility Guidelines

When targeting Android Gradle Plugin 9.x+ (e.g. AGP 9.0+, Gradle 9.6+), several architectural changes across the build toolchain and Kotlin ecosystem must be observed:

#### Official Android Kotlin Support Compatibility
According to Google's official [Android Kotlin Support Matrix](https://developer.android.com/build/kotlin-support):
- Kotlin 2.0 is only supported up to AGP 8.3 (AGP 8.7.x supports Kotlin 2.0.21).
- **AGP 9.x+ (specifically 9.0.28+) requires Kotlin 2.3+**.
- Attempting to compile AGP 9.x+ projects with Kotlin 2.0 results in compiler and plugin version mismatches.
- Version alignment for AGP 9.x+:
  - `kotlin = "2.3.20"`
  - `ksp = "2.3.12"`
  - `hilt = "2.59.2"`
  - `room = "2.7.2"`

#### Built-in Kotlin Android Support (No `kotlin.android` in Android Modules)
- **AGP 9.x+**: Native Kotlin support is built directly into `com.android.application` and `com.android.library`. Applying `alias(libs.plugins.kotlin.android)` causes a Gradle configuration collision:
  ```
  Failed to apply plugin 'org.jetbrains.kotlin.android'.
  > Cannot add extension with name 'kotlin', as there is an extension already registered with that name
  ```
  **Remedy**: In AGP 9.x+, omit `alias(libs.plugins.kotlin.android)` from all Android library and application modules. Pure Kotlin JVM modules (`:core:utils`, `:core:model`, `:feature:*-api`) continue applying `alias(libs.plugins.kotlin.jvm)`.
- **AGP 8.x**: Android library modules must continue applying both `alias(libs.plugins.android.library)` and `alias(libs.plugins.kotlin.android)`.

#### Dagger Hilt & Variant API (`BaseExtension` Removal)
- **AGP 9.x+**: AGP 9 removed the legacy `com.android.build.gradle.BaseExtension` in favor of the new Android Gradle Plugin Variant API. Dagger Hilt Gradle Plugin versions prior to 2.59.2 fail with `Android BaseExtension not found`.
- **Legacy Variant API Removed**: AGP 9 completely removed the `android.enableLegacyVariantApi` flag. Setting `android.enableLegacyVariantApi=true` causes an immediate build failure:
  ```
  EvalIssueException: The option 'android.enableLegacyVariantApi' is no longer supported and has been removed.
  ```
  **Remedy**:
  1. Do NOT set `android.enableLegacyVariantApi` in `gradle.properties`.
  2. Use Dagger Hilt `2.59.2+` in `gradle/libs.versions.toml`.
  3. In library submodules (`:core:*`, `:feature:*-data`, `:feature:*`), process Hilt dependencies via KSP (`implementation(libs.hilt.android)` + `ksp(libs.hilt.compiler)`). Library submodules do not require `alias(libs.plugins.hilt)` to be applied.

#### Gradle Properties Compatibility Configuration (`gradle.properties`)
Modern environments (such as Gradle daemons on Java 25+ or AGP 9.x+) require two compatibility flags in `gradle.properties`:
1. **Java 25+ Daemon Target Compatibility**:
   ```properties
   kotlin.jvm.target.validation.mode=warning
   ```
   When the Gradle daemon executes under modern JDKs (such as JDK 25 toolchains), Kotlin compilation may warn or fail when the Java bytecode target does not yet support JDK 25 (`compileJava (25)` vs `compileKotlin (24)`). Setting this flag to `warning` prevents fatal compilation halts.
2. **KSP SourceSets Access**:
   ```properties
   android.disallowKotlinSourceSets=false
   ```
   AGP 9 natively disallows plugins from mutating `kotlin.sourceSets` by default. Because KSP registers generated source directories into Kotlin source sets, this property must be set to `false` to permit KSP code generation.

#### Summary Matrix

| Configuration / Scope | AGP 8.x (Default) | AGP 9.x+ |
| :--- | :--- | :--- |
| **Kotlin Version** | `2.0.21` | `2.3.20` (per official Google support table) |
| **KSP Version** | `2.0.21-1.0.28` | `2.3.12` |
| **Dagger Hilt Version** | `2.51.1` | `2.59.2+` |
| **Room Version** | `2.6.1` | `2.7.2` (KSP2 compatibility fix) |
| **Android Library Modules** (`:core:ui`, `:feature:*`) | `android.library` + `kotlin.android` | `android.library` only (omits `kotlin.android`) |
| **Pure Kotlin Modules** (`:core:model`, `:feature:*-api`) | `kotlin.jvm` | `kotlin.jvm` |
| **Hilt in Library Submodules** | `ksp` (+ optional `hilt`) | `ksp(libs.hilt.compiler)` only (omits `hilt` plugin) |
| **Root `build.gradle.kts`** | `kotlin.android apply false` declared | `kotlin.android apply false` omitted |
| **`android.enableLegacyVariantApi`** | Optional | **REMOVED** (Causes `EvalIssueException` if set) |
| **`kotlin.jvm.target.validation.mode`** | Optional | `warning` (Prevents Java 25 target failure) |
| **`android.disallowKotlinSourceSets`** | Optional / Ignored | `false` (Required for KSP code generation) |