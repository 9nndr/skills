# Template-Driven Scaffolding & Prompt Guide

Guide for scaffolding new features and 5-layer test suites by substituting `Foo` abstractions with your business domain (e.g. `Article`, `Podcast`, `Weather`) using either an AI coding assistant (Claude Code, Antigravity, Copilot, AutoGen) or the CLI engine.

---

## 1. Scaffold Project

Prompt your coding agent to activate [`arch-template-driven-agent-framework`](arch-template-driven-agent-framework/SKILL.md) to scaffold a complete multi-module feature triad:

* **Pattern 1: Shared Item Model (Default)**:
Uses [arch-multi-module-project-structure/assets/MultiModuleProjectStructureTemplate_Pattern1_Shared-FooItemsRepository.md](arch-multi-module-project-structure/assets/MultiModuleProjectStructureTemplate_Pattern1_Shared-FooItemsRepository.md)

  _Pattern 1: List Prompt_
  > *"Scaffold a new 'Article' list feature with bobkt templates."*
  *Scaffolds standard list feature where `:feature:foo-list` consumes `FooItem` metadata from `:feature:foo-list-api`.*
  
  _Pattern 1: Detail Prompt_
  > *"Scaffold a new 'Article' detail feature with bobkt templates."*
  *Scaffolds standard detail feature where `:feature:foo-detail` consumes `FooItem` metadata from `:feature:foo-list-api` via a shared FooItemsRepository.*

* **Pattern 2: Separate Detail Model (Explicit Opt-In)**:
Uses: [arch-multi-module-project-structure/assets/MultiModuleProjectStructureTemplate_Pattern2_Separate-FooDetailItemsRepository.md](arch-multi-module-project-structure/assets/MultiModuleProjectStructureTemplate_Pattern2_Separate-FooDetailItemsRepository.md)

  _Pattern 2: Detail Prompt_
  > *"Scaffold a new `Article' detail feature using a detail item model with bobkt templates."*
  *Strictly gated; scaffolds dedicated `FooDetail` domain models, heterogeneous rich content insets (`DetailInsetItem`), separate `FooDetailRepository`, Room `FooDetailEntityDao`, and polymorphic LazyColumn detail screens.*

> [!IMPORTANT]
> **Pattern Routing Guardrail**: Pattern 2 separate detail templates (`FooDetail`, `DetailInsetItem`, `FooDetailRepository`, etc.) MUST ONLY be generated when the prompt explicitly requests a `"detail item model"` (or `"dedicated detail model"`). All general scaffolding prompts default to Pattern 1.

The agent leverages
the [Scaffolding Prompt Template](arch-template-driven-agent-framework/assets/FeatureScaffoldingPromptTemplate.md)
and validates output against
the [Architecture Verification Checklist](arch-template-driven-agent-framework/assets/ArchitectureVerificationPromptTemplate.md).

---

## 2. Scaffold Module

When building out or modifying a project incrementally, prompt your agent to scaffold a specific architectural module by targeting its skill directory.

| Target Module | Skill Directory | Example Prompt |
|:---|:---|:---|
| **Core Database** | `core-database-item-dao` | Scaffold a new Room Database entity and DAO for 'Article' using the `core-database-item-dao` skill. |
| **Core Network** | `core-network` | Scaffold Retrofit services and wire models for 'Article' using the `core-network` skill. |
| **Domain UseCase** | `domain-usecase` | Scaffold business logic use cases for 'Article' using the `domain-usecase` skill. |
| **Data Repository** | `data-repository` | Scaffold an offline-first repository for 'Article' using the `data-repository` skill. |
| **UI Screen** | `ui-screen` | Scaffold a Jetpack Compose screen for 'Article' using the `ui-screen` skill. |
| **UI ViewModel** | `ui-viewmodel` | Scaffold a StateFlow-backed ViewModel for 'Article' using the `ui-viewmodel` skill. |
| **Outbox Sync** | `core-outbox-dispatcher` | Scaffold WorkManager background sync logic for 'Article' using the `core-outbox-dispatcher` skill. |

---

## 3. Scaffold Component

When you only need to scaffold a single specific class or entity, prompt your agent to use an individual component template.

| Target Component | Asset Template | Example Prompt |
|:---|:---|:---|
| **Domain Model** | `FooItemTemplate.md` | Scaffold an 'Article' domain model using `FooItemTemplate.md`. |
| **Domain UseCase** | `PerformFooActionUseCaseTemplate.md` | Scaffold a 'TrackArticleEngagementUseCase' using `PerformFooActionUseCaseTemplate.md`. |
| **Data Repository** | `OfflineFirstFooItemsRepositoryTemplate.md` | Scaffold an 'OfflineFirstArticleRepository' using `OfflineFirstFooItemsRepositoryTemplate.md`. |
| **Network Model** | `NetworkItemTemplate.md` | Scaffold a 'NetworkArticle' wire model using `NetworkItemTemplate.md`. |
| **Remote DataSource** | `RemoteDataSourceTemplate.md` | Scaffold an 'ArticleRemoteDataSource' interface using `RemoteDataSourceTemplate.md`. |
| **Room Entity** | `FooItemEntityTemplate.md` | Scaffold an 'ArticleEntity' using `FooItemEntityTemplate.md`. |
| **Room DAO** | `FooItemEntityDaoTemplate.md` | Scaffold an 'ArticleEntityDao' using `FooItemEntityDaoTemplate.md`. |
| **UI Screen** | `FooListScreenTemplate.md` | Scaffold an 'ArticleListScreen' composable using `FooListScreenTemplate.md` (or `FooListScreenStaleWhileRevalidateTemplate.md` for pull-to-refresh). |
| **UI ViewModel** | `FooListPullToRefreshViewModelTemplate.md` | Scaffold an 'ArticleListViewModel' using `FooListPullToRefreshViewModelTemplate.md`. |
| **UI State** | `FooUiStateTemplate.md` | Scaffold an 'ArticleUiState' using `FooUiStateTemplate.md`. |
| **Hilt DI Module** | `FooItemsRepositoryHiltModuleTemplate.md` | Scaffold an 'ArticleRepositoryHiltModule' using `FooItemsRepositoryHiltModuleTemplate.md`. |

*(Any template from the `assets/` directories across `bobkt-compose-agent-skills` can be scaffolded by referencing its exact filename in your prompt.)*

---

## 4. CLI Scaffolding Engine

Run the automated Python generator to scaffold the feature triad directly:

* **Default (Pattern 1 - Shared Item Model)**:
  ```bash
  python3 arch-template-driven-agent-framework/scripts/scaffold_feature.py \
    --name Article \
    --package com.example.fooapp.feature.article \
    --output ./output
  ```

* **Dedicated Detail Model (Pattern 2 - Explicit Opt-In)**:
  ```bash
  python3 arch-template-driven-agent-framework/scripts/scaffold_feature.py \
    --name Article \
    --package com.example.fooapp.feature.article \
    --output ./output \
    --dedicated-detail
  ```

* **Greenfield Scaffolding (Force Core Scaffolding)**:
  ```bash
  python3 arch-template-driven-agent-framework/scripts/scaffold_feature.py \
    --name Article \
    --package com.example.fooapp.feature.article \
    --output ./output \
    --scaffold-core
  ```

* **Core Platform Bootstrap Only**:
  ```bash
  python3 arch-template-driven-agent-framework/scripts/scaffold_feature.py \
    --output ./output \
    --core-only
  ```

> [!NOTE]
> **Automated Final Steps**: Upon completing scaffolding, the CLI script automatically:
> 1. Stages all changes with `git add .` so files are immediately visible in Android Studio Version Control.
> 2. Executes `./gradlew tasks` to sync the newly registered Gradle modules.
> 3. Reminds the engineer: *"Click the Sync Project with Gradle Files elephant icon"* in Android Studio to refresh IDE project indexing.

---

## 5. Detail Architecture: Shared Item (Default) vs. Dedicated Detail

When scaffolding a feature containing list and detail views, `bobkt` provides two architectural patterns:

| Dimension | Pattern 1: Shared Item Model (Default) | Pattern 2: Dedicated Detail Model (Opt-In) |
|:---|:---|:---|
| **Specification** | Return Zero App Architecture | vrickey123 Modular Detail Specification |
| **Activation** | Default (*"Scaffold a new 'Article' list feature..."* or *"Scaffold a new 'Article' detail feature..."*) | Explicit (*"Scaffold a new 'Article' detail feature using a detail item model..."*) |
| **Domain Model** | [`FooItem`](data-model/references/documentation.md) wrapped in [`FooItemDetail`](data-model/references/documentation.md) | Authoritative [`FooDetail`](data-model/references/documentation.md) with [`DetailInsetItem`](data-model/references/documentation.md) |
| **Repository** | Reuses [`FooItemsRepository`](data-repository/references/documentation.md) (`observeItem`) | Dedicated [`FooDetailRepository`](data-repository/references/documentation.md) (`observeDetail`) |
| **UseCase** | [`GetFooItemDetailUseCase`](domain-usecase/references/documentation.md) (`combine(item, comments)`) | [`GetFooDetailUseCase`](domain-usecase/references/documentation.md) (`observeDetail`) |
| **Persistence / Network** | L1 Memory + L2 [`FooItemEntityDao`](core-database-item-dao/references/documentation.md) | Dedicated Room [`FooDetailEntityDao`](core-database-item-dao/references/documentation.md) & [`NetworkDetail`](core-network/references/documentation.md) |
| **UI Presentation** | Standard Card Expansion (`FooDetailScreen`) | Polymorphic LazyColumn with rich insets (`FooDetailPattern2Screen`) |
| **Best Used For** | Standard CRUD, social feeds, lightweight previews | Editorial content, news articles, heterogeneous media feeds |

* **Shared Item Model (Pattern 1 - Default)**: Uses [MultiModuleProjectStructureTemplate_Pattern1_Shared-FooItemsRepository.md](arch-multi-module-project-structure/assets/MultiModuleProjectStructureTemplate_Pattern1_Shared-FooItemsRepository.md). By default, the detail screen reuses the list entity [`FooItem`](data-model/references/documentation.md). [`FooDetailViewModel`](ui-viewmodel/references/documentation.md) and [`GetFooItemDetailUseCase`](domain-usecase/references/documentation.md) consume [`FooItemsRepository`](data-repository/references/documentation.md) directly without creating duplicate network round-trips or dedicated detail tables.
* **Separate Detail Model (Pattern 2 - Explicit Opt-In)**: Strictly gated behind prompts requesting a `"detail item model"` (or `"dedicated detail model"`) or the `--dedicated-detail` CLI flag. Uses [MultiModuleProjectStructureTemplate_Pattern2_Separate-FooDetailItemsRepository.md](arch-multi-module-project-structure/assets/MultiModuleProjectStructureTemplate_Pattern2_Separate-FooDetailItemsRepository.md). Scaffolds authoritative [`FooDetail`](data-model/references/documentation.md), polymorphic content blocks ([`DetailInsetItem`](data-model/references/documentation.md)), separate Room cache ([`DetailEntity`](core-database-item-dao/references/documentation.md), [`FooDetailEntityDao`](core-database-item-dao/references/documentation.md)), and dedicated repository ([`FooDetailRepository`](data-repository/references/documentation.md)).

---

## 6. Template-Driven Test Scaffolding Across the 5-Layer Pyramid

Prompt your coding agent to scaffold tests across official Android testing categories grounded in [`TestScaffoldingPromptTemplate.md`](arch-testing-strategies/assets/TestScaffoldingPromptTemplate.md):

| Category    | Subject             | Runtime | Test Runner                 | Directory     | Prompt                                                                            |
|-------------|---------------------|---------|-----------------------------|---------------|-----------------------------------------------------------------------------------|
| Application | `AppNav`            | Android | AndroidJUnit4               | `androidTest` | Scaffold an AppNav E2E instrumentation test with bobkt templates.                 |
| Feature     | `FooScreen`         | Android | AndroidJUnit4               | `androidTest` | Scaffold an ArticleScreen Compose UI test with bobkt templates.                   |
| Feature     | `FooSyncWorker`     | JVM     | AndroidJUnit4 (Robolectric) | `test`        | Scaffold an ArticleSyncWorker Robolectric test with bobkt templates.              |
| Component   | `FooListItemCard`   | Android | AndroidJUnit4               | `androidTest` | Scaffold an ArticleListItemCard Compose UI test with bobkt templates.   |
| Component   | `FooItemEntityDao`  | JVM     | AndroidJUnit4 (Robolectric) | `test`        | Scaffold an ArticleItemEntityDao Robolectric test with bobkt templates.           |
| Component   | `FooViewModel`      | JVM     | JUnit4                      | `test`        | Scaffold an ArticleListViewModel coroutines test with bobkt templates.            |
| Unit        | `FooMapper`         | JVM     | JUnit4                      | `test`        | Scaffold an ArticleMapper unit test with bobkt templates.                         |
| Unit        | `FooUseCase`        | JVM     | JUnit4                      | `test`        | Scaffold an ArticleUseCase unit test with bobkt templates.                        |
