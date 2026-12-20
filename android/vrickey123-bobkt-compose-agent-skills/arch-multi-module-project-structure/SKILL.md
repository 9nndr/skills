---
name: arch-multi-module-project-structure
description: Design and structure Gradle multi-module Android projects using feature triads (:api, :data, UI) and leaf core libraries to enforce ABI isolation and maximize build parallelism.
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-09-15'
  keywords:
  - Multi-Module
  - Gradle
  - Clean Architecture
  - Feature Triads
  - ABI Isolation
  - Dependency Graph
---

# Architecture: Multi-Module Project Structure

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| Feature Triad | Three modules per feature: `:feature:*-api` (contracts), `:feature:*-data` (storage & wire), and `:feature:*-list` / `:feature:*-detail` (UI). |
| ABI Isolation | Changes to implementation details in `-data` or UI do not trigger recompiles in dependent modules. |
| Leaf Core Modules | Horizontal infrastructure (`:core:network`, `:core:database`, `:core:concurrency`, `:core:ui`, `:core:utils`) with zero feature dependencies. |
| Dependency Inversion | `:feature:*-data` depends on `:feature:*-api` to implement repositories bound via Hilt. |
| Prompt Routing | Default to Pattern 1 (Shared Item Model); opt-in to Pattern 2 (Dedicated Detail Model) only with explicit phrase. |

## Module Graph Layout

```mermaid
graph TD
    App[":app"] --> FeatureList[":feature:foo-list"]
    App --> FeatureDetail[":feature:foo-detail"]
    
    FeatureList --> FeatureListData[":feature:foo-list-data"]
    FeatureList --> FeatureListApi[":feature:foo-list-api"]
    FeatureList --> CoreUi[":core:ui"]
    
    FeatureDetail --> FeatureListApi
    FeatureDetail --> CoreUi
    
    FeatureListData --> FeatureListApi
    FeatureListData --> CoreDatabase[":core:database"]
    FeatureListData --> CoreNetwork[":core:network"]
    FeatureListData --> CoreOutbox[":core:outbox"]
    FeatureListData --> CoreConcurrency[":core:concurrency"]
    
    CoreDatabase --> CoreUtils[":core:utils"]
    CoreNetwork --> CoreUtils[":core:utils"]
    CoreUi --> CoreUtils
    CoreConcurrency --> CoreUtils
```

## Core Rules & Guardrails

1. **Feature Module Triad**: Every feature is partitioned into `:feature:name-list` (or `:feature:name-detail` for UI), `:feature:name-data` (repositories + data sources + Hilt), and `:feature:name-api` (contracts + models).
2. **Decoupled Feature Boundaries**: Feature implementation modules do not import horizontal UI or data modules directly; inter-feature communication routes exclusively through public `:feature:*-api` contracts.
3. **Core Modules as Leaf Nodes**: `:core:network`, `:core:database`, `:core:concurrency`, `:core:ui`, and `:core:utils` are infrastructure leaves with zero dependencies on feature modules.
4. **Pure Kotlin API Boundaries**: `:feature:*-api` modules contain zero Android framework dependencies (`android.*`, Compose, Room, Retrofit).
5. **Package & Namespace Naming Convention**: Fallback defaults to `com.example.fooapp` (`com.example.fooapp.core.<module>` and `com.example.fooapp.feature.<feature>.<layer>`). When an `:app` module exists or the user specifies a company and app name (e.g., `com.<company>.<appname>`), derive all feature and core module namespaces under that root domain: `com.<company>.<appname>.core.<module>` and `com.<company>.<appname>.feature.<feature>.<layer>`.

## Code Templates & Assets

- [MultiModuleProjectStructureTemplate_Pattern1_Shared-FooItemsRepository.md](assets/MultiModuleProjectStructureTemplate_Pattern1_Shared-FooItemsRepository.md)
- [MultiModuleProjectStructureTemplate_Pattern2_Separate-FooDetailItemsRepository.md](assets/MultiModuleProjectStructureTemplate_Pattern2_Separate-FooDetailItemsRepository.md)

## References

- [Multi-Module Documentation](references/documentation.md)
- [Return Zero Deep Dive 06: Multi-Module Build Strategy](https://returnzero.dev/study/mobile/design/android-app-template#dd6)

## Trigger Phrases

- "multi-module project structure", "Gradle feature triad", ":feature:*-api"
- "ABI isolation", "cross-feature communication", "Return Zero DD6"
