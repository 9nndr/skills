# bobkt-compose-agent-skills

**"Bobcat" Kotlin Compose Agent Skills** is an **_experimental_**, 
template-driven AI agent skill repository for Android and Kotlin Multiplatform 
applications following the [agentskills.io](https://agentskills.io/home) specification.

Its goal is to minimize **architectural drift** and **token spend** with 
***modular code templates*** for any domain in a ***multi-module clean architecture***.

The name "bobkt" is a play on ["Uncle Bob" (Robert C. Martin)](https://www.google.com/search?q=uncle+bob+programming),
the software engineer credited with popularizing clean architecture, and [Kotlin's](https://kotlinlang.org/)
abbreviation of "kt". 

![bobkt-compose-agent-skills-logo.jpg](assets/bobkt-compose-agent-skills-logo.jpg)
<p style="text-align: center"><em>A bobcat resting on a Compose UI wireframe — Gemini</em></p>

## Quick Start: Template-Driven Feature Scaffolding
Create new features, modules, or individual components by substituting `Foo` abstractions with your domain (e.g. `Article`, `Podcast`, `Weather`).

See **[PROMPT.md](PROMPT.md)** for detailed scaffolding instructions, agent prompts, and architectural options at three granularity levels:

1. **[Scaffold Project](PROMPT.md#1-scaffold-project)**: Scaffold a complete multi-module feature triad (List & Detail patterns).
   > *"Scaffold a new 'Article' list feature with bobkt templates."*
   > 
   > *"Scaffold a new 'Article' detail feature with bobkt templates."*
2. **[Scaffold Module](PROMPT.md#2-scaffold-module)**: Build out a specific architectural layer (e.g., `core-database-item-dao`, `ui-screen`).
   > *"Scaffold a new Room Database entity and DAO for 'Article' using the `core-database-item-dao` skill."*
3. **[Scaffold Component](PROMPT.md#3-scaffold-component)**: Scaffold single, specific classes using individual asset templates.
   > *"Scaffold an 'Article' domain model using `FooItemTemplate.md`."*

---

## Goal
`bobkt` provides modular agent skills that can scaffold `foo-list` and `foo-detail` features using modular 
code templates within a closed clean architecture. 

By constraining AI agents to proven templates rather than open-ended generation, it aims to minimize **architectural drift** and **token spend** for any domain in a **multi-module clean architecture**.

1. **Creation: Template-driven** Generate Kotlin & Compose code following clean architecture design pattern.
2. **Evaluation: Bridge AI and Traditional Testing** with static template analysis using Ralph loop with generated Kotlin unit, integration, and UI tests across the 5-layer test pyramid.
3. **Token Sipping**: prevent unbounded AI calls by driving LLM models and agentic workflows within hierarchical context protocol inside a closed clean architecture.

### The Three Horsemen of AI Productivity
*Architectural Drift, Agent Sprawl, and Token Spend*

![The Three Horsemen of AI Productivity](assets/three-horsemen-of-ai-productivity.png)

- **Architectural Drift:** When unconstrained agents generate code in isolation, the codebase loses architectural consistency and feature releases become risky.
- **Agent Sprawl:** Without clear task orchestration toward a shared goal, parallel agents overlap, diverge, and stall iterative delivery.
- **Token Spend:** Token usage and CI costs inflate unless agents are constrained to reuse existing core infrastructure.

All three compound with technical and organizational scale.

> [!TIP]
> As engineering teams and codebases scale, clean architecture pays the same dividends for AI-driven development—directly countering all three horsemen:
>
> 1. **Prevent Architectural Drift:** Plug in a new `Feature A` cleanly without risky side effects in `Feature B` or `Core Infrastructure C`.
> 2. **Curb Agent Sprawl & Save Time:** Parallelize isolated tasks in an agent orchestrator while cutting prompting turns, feature delivery cycles, build times, and test suite runs.
> 3. **Control Token & CI Spend:** Lower token usage and CI overhead by constraining agents to reuse existing core infrastructure instead of duplicating it.

### agentskills.io Specification
Each skill folder is a self-contained capability adhering to
the [agentskills.io](https://agentskills.io/home) specification:

```
my-skill/
├── SKILL.md          # Required: metadata + agent instructions
├── scripts/          # Optional: executable utilities
├── references/       # Optional: canonical technical documentation
├── assets/           # Optional: production code templates (*Template.md) & diagrams
└── ...
```

### Token Sipping Protocol
To minimize token spend, agent sprawl, and architectural drift;
coding agents query information in strict ascending hierarchy:

```
Level 0: Skill Metadata (SKILL.md)
  ➔ Level 1: Approved Code Template (assets/*Template.md)
    ➔ Level 2: Mermaid Sequence Diagram (assets/*.md)
      ➔ Level 3: Component Specification (references/documentation.md)
        ➔ Level 4: External Literature & Web Docs (On-demand fallback)
```

#### Case Study: [`bobkt-weather`](https://github.com/vrickey123/bobkt-weather)
Empirical comparisons from the **[bobkt-weather](https://github.com/vrickey123/bobkt-weather)** demo application comparing template-driven scaffolding (`bobkt`) against unconstrained autonomous agent generation (across 10 modules, 48 scaffolded files, and a 13-class test suite):

| Metric Category | With `bobkt` Templates *(Actual Session)* | Unconstrained LLM Estimate *(Baseline)* | Efficiency / Savings |
| :--- | :---: | :---: | :---: |
| **User Prompts / Main Agent Turns** | **31 prompts / 31 turns** | **85 – 135 prompts / 90 – 140 turns** | **~3.5x faster completion** |
| **Estimated Total Cost (USD)** | **~$1.016 USD** | **~$4.520 USD** | **~77.5% Cost Savings** |
| **Model Generation Tokens** *(Code & Reasoning)* | **~22,950 tokens** | **~160,000 – 255,000 tokens** | **~3x – 5x lower** |
| **Ingested Context Tokens** *(Logs, Reads, Diffs)* | **~224,000 tokens** | **~900,000 – 1,600,000 tokens** | **~75% Token Savings** |
| **Gradle Builds & Test Runs Executed** | **21 builds / test passes** | **60 – 90 test iterations** | **~80% fewer build iterations** |

<p align="center">
  <img src="assets/bobkt-weather-screenshot.png" alt="bobkt-weather Compose UI screenshot" width="300" />
</p>

> [!NOTE]
> See the **[bobkt-weather](https://github.com/vrickey123/bobkt-weather)** repository and its full **[Scaffolding Token Usage & Efficiency Report](https://github.com/vrickey123/bobkt-weather/blob/feature/scaffold-project/SCAFFOLDING_TOKEN_REPORT.md)** for complete phase-by-phase breakdowns, cache-read totals, and verification logs.


## System Architecture
The project follows the [Return Zero Android App Template](https://returnzero.dev/study/mobile/design/android-app-template),
a 6-layer offline-first architecture where UI observes unidirectional reactive
cache flows.

At a high-level, it consists of six layers: UI, Domain, Data, Local Storage,
Network, Backend.

- **Top three layers (UI, Domain, Data)** are the presentation & business logic,
  which are owned by the mobile client.
- **Bottom three layers (Local Storage, Network, Backend)** are core/common
  platform infrastructure.
- **Key characteristics** include multi-level caching, optimistic writes, and a
  persistent offline-first outbox borrowed from email client architecture to
  prevent user-generated content loss and mobile-server mismatches when a POST
  request fails.

![ReturnZero_App-Template_L3_High-Level-Design.png](arch-mobile-system-design/assets/ReturnZero_App-Template_L3_High-Level-Design.png)

_Source: [Return Zero App Template - High Level Design](https://returnzero.dev/study/mobile/design/android-app-template#design). Highly recommended. Please consider a subscription._

### Multi-Module Structure
The multi-module project structure enforces the six-layer mobile system design
across Android `app` and `library` modules.

The module structure follows a "by-the-book" clean architecture that separates 
ui, data, and domain into `foo`, `foo-data`, and `foo-api` modules. The 
`foo-data` module depends on the `foo-api` domain module. See [Now In Android discussion 1273 ](https://github.com/android/nowinandroid/discussions/1273).

Project's Multi-Module Templates:
1. [Pattern 1: Shared FooItemsRepository](arch-multi-module-project-structure/assets/MultiModuleProjectStructureTemplate_Pattern1_Shared-FooItemsRepository.md)
2. [Pattern 2: Separate FooDetailItemsRepository](arch-multi-module-project-structure/assets/MultiModuleProjectStructureTemplate_Pattern2_Separate-FooDetailItemsRepository.md)

```
    project-root/
    ├── app/                      # Client App
    │   ├── ui/                   # MainActivity-Compose hook, MainApplication
    │   ├── navigation/           # AppNavHost
    │   └── di/
    ├── feature/                  # Client Presentation & Business Logic
    │   ├── foo-list/             # FooListScreen, FooListViewModel
    │   ├── foo-list-data/        # OfflineFirstFooItemsRepository, FooItemMapper
    │   ├── foo-list-api/         # FooItem, interface FooItemsRepository, UseCases
    │   ├── foo-detail/           
    │   ├── foo-detail-data/
    │   └── foo-detail-api/
    └── core/                     # Core/Common Platform Infrastructure
        ├── concurrency/          # Coroutine dispatchers & ApplicationScope
        ├── outbox-dispatcher/    # Background processing for user OutboxActions
        ├── network/              # RemoteDataSource (OkHttp, Retrofit), NetworkItem
        ├── database/             # Room AppDatabase, DAOs, ItemEntity
        ├── image/                # Coil ImageLoader & AsyncImage
        ├── ui/                   # Shared Compose UI component library 
        ├── design-system/        # Compose theme, design tokens
        └── utils/
```

### Test Strategy
#### Verification
- **Static template analysis** verifies code generation matches component
  pattern
- **Builds verify layers** at compile-time with DI Graph
- **5-layer test pyramid** Kotlin tests run locally or on CI remote device
  clouds to verify expected results, screenshots, and critical user journey.

#### AI Paradigm: Static Template Analysis & Improvement with Ralph Loop
The AI paradigm for verification follow's Microsoft's Ralph Loop for iterative
improvement. The [tests/scenarios](tests/scenarios) directory for the Agent to 
check its quality is analogous to a traditional paradigm's test directory of 
unit tests. Upon reaching one of the stop conditions such as 85% quality score
or a maximum of 5 loops, the AI Agent will exit the loop.

See [tests/README.md](tests/README.md) for this project and 
[Microsoft Skills: Testing with Ralph Loop](https://github.com/microsoft/skills/blob/f7d8a83e55ab7bf125cb1134e892302c2344592e/tests/README.md#ralph-loop)
for the concept.

```
Ralph Loop (Iterative Improvement)
The Ralph Loop provides automated convergence for coding agents:

Generate ➔ Evaluate ➔ Analyze Violations ➔ Re-generate (with Feedback)
   ▲                                               │
   └───────────────────────────────────────────────┘
            (Loop until threshold met)            
```

#### Traditional Paradigm: Kotlin Code Generation for Automated Testing with 5-Layer Test Pyramid
The traditional paradigm for verification follows the Android 5-layer test 
pyramid. In short, the agent skill will generate Kotlin code for unit, 
integration, and UI tests that can run locally or on CI. 

> 💰 Key Point: This spends tokens once for the code generation and not on every 
> verification.

See the official 
[Android Testing Strategies](https://developer.android.com/training/testing/fundamentals/strategies) 
for the concept. See [Testing Strategies Skill](arch-testing-strategies/SKILL.md)
and [Testing Documentation](arch-testing-strategies/references/documentation.md) 
for this project.

![android-5-layer-test-pyramid.png](assets/android-5-layer-test-pyramid.png)

See [`TestScaffoldingPromptTemplate.md`](arch-testing-strategies/assets/TestScaffoldingPromptTemplate.md)
for testing prompt recipes:

| Category    | Subject            | Runtime | Test Runner        | Directory     | Prompt                                                                            |
|-------------|--------------------|---------|--------------------|---------------|-----------------------------------------------------------------------------------|
| Application | `AppNav`           | Android | composeTestRule    | `androidTest` | Scaffold an AppNav E2E instrumentation test with bobkt templates.                 |
| Feature     | `FooScreen`        | Android | composeTestRule    | `androidTest` | Scaffold an ArticleScreen Compose UI test with bobkt templates.                   |
| Feature     | `FooSyncWorker`    | JVM     | Robolectric        | `test`        | Scaffold an ArticleSyncWorker Robolectric test with bobkt templates.              |
| Component   | `FooListItemCard`  | Android | composeTestRule    | `androidTest` | Scaffold an ArticleListItemCard Compose UI test with bobkt templates.   |
| Component   | `FooItemEntityDao` | JVM     | Robolectric        | `test`        | Scaffold an ArticleItemEntityDao Robolectric test with bobkt templates.           |
| Component   | `FooViewModel`     | JVM     | JUnit4             | `test`        | Scaffold an ArticleListViewModel coroutines test with bobkt templates.            |
| Unit        | `FooMapper`        | JVM     | JUnit4             | `test`        | Scaffold an ArticleMapper unit test with bobkt templates.                         |
| Unit        | `FooUseCase`       | JVM     | JUnit4             | `test`        | Scaffold an ArticleUseCase unit test with bobkt templates.                        |

## Project Status & Roadmap
Templates for Kotlin MultiPlatform compatibility are coming next.

| Layer    | androidx    | Kotlin MultiPlatform |
|----------|-------------|----------------------|
| Local DB | Room ✅     | SQLDelight ⏳        |
| Network  | Retrofit ✅ | Ktor ⏳              |
| DI       | Hilt ✅     | Koin / Dagger ⏳     |

See: [Relationship between Compose Multiplatform and Jetpack Compose](https://kotlinlang.org/docs/multiplatform/compose-multiplatform-and-jetpack-compose.html#technical-details).

## Attributions & Literature
- **[Return Zero](https://returnzero.dev/study/mobile/design/android-app-template)**: 
  Android App Template
- **[Google Now in Android](https://github.com/android/nowinandroid/discussions/1273)**:
  Clean Architecture vs Google Core/Common Model Pattern
- **[Android Testing Strategies](https://developer.android.com/training/testing/fundamentals/strategies)**: 
  Official 5-layer test pyramid and testing guides.
- **[Microsoft DevBlogs](https://devblogs.microsoft.com/all-things-azure/context-driven-development-agent-skills-for-microsoft-foundry-and-azure/)**:
  Context-Driven Development & Agent Skills
- **Anthropic / Open Source [agentskills.io](https://agentskills.io/home)**:
  Standard specification for AI coding assistant skills.

---

## Template Classes & Composables

The `Foo` placeholder name is used for reusable code templates read by the AI
agent.

- `:feature:*-api`
  - `:feature:foo-list-api`
    - [`FooItemTemplate.md`](data-model/assets/FooItemTemplate.md)
    - [`FooCountersTemplate.md`](data-model/assets/FooCountersTemplate.md)
    - [`FooActionsTemplate.md`](data-model/assets/FooActionsTemplate.md)
    - [`FooActionKindTemplate.md`](data-model/assets/FooActionKindTemplate.md)
    - [`CommentTemplate.md`](data-model/assets/CommentTemplate.md)
    - [`ActionStateTemplate.md`](data-model/assets/ActionStateTemplate.md)
    - [`OutboxActionTemplate.md`](data-model/assets/OutboxActionTemplate.md)
    - [`OfflineFirstFooItemsRepositoryTemplate.md`](data-repository/assets/OfflineFirstFooItemsRepositoryTemplate.md)
    - [`ObserveFooItemsUseCaseTemplate.md`](domain-usecase/assets/ObserveFooItemsUseCaseTemplate.md)
    - [`ObserveFooItemStaleWhileRevalidateUseCaseTemplate.md`](domain-usecase/assets/ObserveFooItemStaleWhileRevalidateUseCaseTemplate.md)
    - [`PerformFooActionUseCaseTemplate.md`](domain-usecase/assets/PerformFooActionUseCaseTemplate.md)
    - [`RefreshFooItemsUseCaseTemplate.md`](domain-usecase/assets/RefreshFooItemsUseCaseTemplate.md)
    - [`GetFooItemDetailUseCaseTemplate.md`](domain-usecase/assets/GetFooItemDetailUseCaseTemplate.md) (Pattern 1)
  - `:feature:foo-detail-api`
    - [`FooItemDetailTemplate.md`](data-model/assets/FooItemDetailTemplate.md) (Pattern 1)
    - [`FooDetailTemplate.md`](data-model/assets/FooDetailTemplate.md) (Pattern 2)
    - [`DetailInsetItemTemplate.md`](data-model/assets/DetailInsetItemTemplate.md) (Pattern 2)
    - [`OfflineFirstFooDetailRepositoryTemplate.md`](data-repository/assets/OfflineFirstFooDetailRepositoryTemplate.md) (Pattern 2)
    - [`ObserveFooDetailUseCaseTemplate.md`](domain-usecase/assets/ObserveFooDetailUseCaseTemplate.md) (Pattern 2)
    - [`RefreshFooDetailUseCaseTemplate.md`](domain-usecase/assets/RefreshFooDetailUseCaseTemplate.md) (Pattern 2)
- `:feature:*-data`
  - `:feature:foo-list-data`
    - [`FooItemEntityTemplate.md`](core-database-item-dao/assets/FooItemEntityTemplate.md)
    - [`ItemRemoteKeyEntity.md`](core-database-item-dao/assets/ItemRemoteKeyEntity.md)
    - [`FooItemEntityDaoTemplate.md`](core-database-item-dao/assets/FooItemEntityDaoTemplate.md)
    - [`ItemRemoteKeyDao.md`](core-database-item-dao/assets/ItemRemoteKeyDao.md)
    - [`OutboxActionDaoTemplate.md`](core-database-outbox-dao/assets/OutboxActionDaoTemplate.md)
    - [`OfflineFirstFooItemsRepositoryTemplate.md`](data-repository/assets/OfflineFirstFooItemsRepositoryTemplate.md)
    - [`FooItemMapperTemplate.md`](data-repository/assets/FooItemMapperTemplate.md)
    - [`FooItemRemoteMediatorTemplate.md`](data-repository/assets/FooItemRemoteMediatorTemplate.md)
    - [`FooItemsRepositoryHiltModuleTemplate.md`](arch-hilt-dependency-injection/assets/FooItemsRepositoryHiltModuleTemplate.md)
  - `:feature:foo-detail-data`
    - [`DetailEntityTemplate.md`](core-database-item-dao/assets/DetailEntityTemplate.md) (Pattern 2)
    - [`FooDetailEntityDaoTemplate.md`](core-database-item-dao/assets/FooDetailEntityDaoTemplate.md) (Pattern 2)
    - [`FooDetailDaoRobolectricTestTemplate.md`](arch-testing-strategies/assets/FooDetailDaoRobolectricTestTemplate.md) (Pattern 2)
    - [`FooDetailFakeDaoTestTemplate.md`](arch-testing-strategies/assets/FooDetailFakeDaoTestTemplate.md) (Pattern 2)
    - [`OfflineFirstFooDetailRepositoryTemplate.md`](data-repository/assets/OfflineFirstFooDetailRepositoryTemplate.md) (Pattern 2)
    - [`FooDetailMapperTemplate.md`](data-repository/assets/FooDetailMapperTemplate.md) (Pattern 2)
    - [`FooDetailHiltModuleTemplate.md`](arch-hilt-dependency-injection/assets/FooDetailHiltModuleTemplate.md) (Pattern 2)
  - `:feature:auth-data`
    - [`AuthRepositoryTemplate.md`](data-repository/assets/AuthRepositoryTemplate.md)
- `:feature:*`
  - `:feature:foo-list`
    - [`FooListViewModelTemplate.md`](ui-viewmodel/assets/FooListViewModelTemplate.md)
    - [`FooListPullToRefreshViewModelTemplate.md`](ui-viewmodel/assets/FooListPullToRefreshViewModelTemplate.md)
    - [`FooUiStateTemplate.md`](arch-mobile-client-unidirectional-data-flow/assets/FooUiStateTemplate.md)
    - [`FooListScreenTemplate.md`](ui-screen/assets/FooListScreenTemplate.md)
    - [`FooListScreenStaleWhileRevalidateTemplate.md`](ui-screen/assets/FooListScreenStaleWhileRevalidateTemplate.md)
    - [`FooListContentTemplate.md`](arch-mobile-client-unidirectional-data-flow/assets/FooListContentTemplate.md)
    - [`FooListTemplate_MVVM.md`](arch-mobile-client-unidirectional-data-flow/assets/FooListTemplate_MVVM.md)
    - [`FooListItemTemplate_MVVM.md`](arch-mobile-client-unidirectional-data-flow/assets/FooListItemTemplate_MVVM.md)
    - [`FooListScreenTemplate_MVVM.md`](arch-mobile-client-unidirectional-data-flow/assets/FooListScreenTemplate_MVVM.md)
    - [`FooListViewModelTemplate_MVVM.md`](arch-mobile-client-unidirectional-data-flow/assets/FooListViewModelTemplate_MVVM.md)
    - [`FooScreenPreviewsTemplate.md`](ui-screen/assets/FooScreenPreviewsTemplate.md)
    - [`FooScreenPreviewsStaleWhileRevalidateTemplate.md`](ui-screen/assets/FooScreenPreviewsStaleWhileRevalidateTemplate.md)
    - [`HiltViewModelTemplate_FeatureViewModel.md`](arch-hilt-dependency-injection/assets/HiltViewModelTemplate_FeatureViewModel.md)
  - `:feature:foo-detail`
    - [`FooDetailViewModelTemplate.md`](ui-viewmodel/assets/FooDetailViewModelTemplate.md) (Pattern 1)
    - [`FooDetailViewModelTemplate_Pattern2.md`](ui-viewmodel/assets/FooDetailViewModelTemplate_Pattern2.md) (Pattern 2)
    - [`FooDetailScreenTemplate.md`](ui-screen/assets/FooDetailScreenTemplate.md) (Pattern 1)
    - [`FooDetailScreenTemplate_Pattern2.md`](ui-screen/assets/FooDetailScreenTemplate_Pattern2.md) (Pattern 2)
  - `:feature:auth`
    - [`LoginViewModelTemplate.md`](ui-viewmodel/assets/LoginViewModelTemplate.md)
- `:core:*`
  - `:core:design-system`
    - [`AppThemeTemplate.md`](core-design-system/assets/AppThemeTemplate.md)
    - [`AppThemeComposeTestTemplate.md`](arch-testing-strategies/assets/AppThemeComposeTestTemplate.md)
  - `:core:ui`
    - [`OfflineBannerTemplate.md`](core-ui/assets/OfflineBannerTemplate.md)
    - [`EmptyStateTemplate.md`](core-ui/assets/EmptyStateTemplate.md)
    - [`ErrorStateTemplate.md`](core-ui/assets/ErrorStateTemplate.md)
    - [`EngagementRowTemplate.md`](core-ui/assets/EngagementRowTemplate.md)
    - [`DataErrorToStringResTemplate.md`](core-ui/assets/DataErrorToStringResTemplate.md)
  - `:core:image`
    - [`AsyncImageTemplate.md`](ui-coil-asyncimage/assets/AsyncImageTemplate.md)
    - [`ImageRequestTemplate.md`](ui-coil-asyncimage/assets/ImageRequestTemplate.md)
    - [`CoilImageLoaderTemplate.md`](data-coil-image-loader/assets/CoilImageLoaderTemplate.md)
  - `:core:network`
    - [`RemoteDataSourceTemplate.md`](core-network/assets/RemoteDataSourceTemplate.md)
    - [`RemoteDataSourceHiltModuleTemplate.md`](arch-hilt-dependency-injection/assets/RemoteDataSourceHiltModuleTemplate.md)
    - [`RetrofitRemoteDataSourceMockWebServerTestTemplate.md`](arch-testing-strategies/assets/RetrofitRemoteDataSourceMockWebServerTestTemplate.md)
    - [`FakeRemoteDataSourceTestTemplate.md`](arch-testing-strategies/assets/FakeRemoteDataSourceTestTemplate.md)
    - [`NetworkItemTemplate.md`](core-network/assets/NetworkItemTemplate.md)
    - [`NetworkItemsPageTemplate.md`](core-network/assets/NetworkItemsPageTemplate.md)
    - [`NetworkOutboxActionRequestTemplate.md`](core-network/assets/NetworkOutboxActionRequestTemplate.md)
    - [`NetworkOutboxActionResponseTemplate.md`](core-network/assets/NetworkOutboxActionResponseTemplate.md)
    - [`NetworkDetailTemplate.md`](core-network/assets/NetworkDetailTemplate.md) (Pattern 2)
    - [`NetworkObserverTemplate.md`](core-network/assets/NetworkObserverTemplate.md)
    - [`RetryInterceptorTemplate.md`](core-network/assets/RetryInterceptorTemplate.md)
    - [`AuthTokenInterceptorTemplate.md`](core-network/assets/AuthTokenInterceptorTemplate.md)
    - [`AuthTokenManagerTemplate.md`](core-network/assets/AuthTokenManagerTemplate.md)
    - [`TokenAuthenticatorTemplate.md`](core-network/assets/TokenAuthenticatorTemplate.md)
    - [`SafeNetworkCallTemplate.md`](core-network/assets/SafeNetworkCallTemplate.md)
    - [`NetworkHiltModuleTemplate.md`](arch-hilt-dependency-injection/assets/NetworkHiltModuleTemplate.md)
  - `:core:database`
    - [`AppDatabaseTemplate.md`](core-database-item-dao/assets/AppDatabaseTemplate.md)
    - [`AppDatabaseHiltModuleTemplate.md`](core-database-item-dao/assets/AppDatabaseHiltModuleTemplate.md)
    - [`DatabaseHiltModuleTemplate.md`](arch-hilt-dependency-injection/assets/DatabaseHiltModuleTemplate.md)
  - `:core:outbox`
    - [`OutboxDispatcherTemplate.md`](core-outbox-dispatcher/assets/OutboxDispatcherTemplate.md)
    - [`SyncWorkerTemplate.md`](core-outbox-dispatcher/assets/SyncWorkerTemplate.md)
    - [`SyncWorkerRobolectricTestTemplate.md`](arch-testing-strategies/assets/SyncWorkerRobolectricTestTemplate.md)
    - [`SyncWorkerFakeTestTemplate.md`](arch-testing-strategies/assets/SyncWorkerFakeTestTemplate.md)
    - [`PushSyncHandlerTemplate.md`](core-outbox-dispatcher/assets/PushSyncHandlerTemplate.md)
  - `:core:concurrency`
    - [`CoroutinesHiltModuleTemplate.md`](arch-hilt-dependency-injection/assets/CoroutinesHiltModuleTemplate.md)
  - `:core:utils`
    - [`RootErrorTemplate.md`](core-utils/assets/RootErrorTemplate.md)
    - [`DataErrorTemplate.md`](core-utils/assets/DataErrorTemplate.md)
    - [`ResultTemplate.md`](core-utils/assets/ResultTemplate.md)
- `src/test` & `src/androidTest` (5-Layer Test Pyramid)
  - Layer 1 (JVM Unit)
    - [`PerformActionUseCaseUnitTestTemplate.md`](arch-testing-strategies/assets/PerformActionUseCaseUnitTestTemplate.md)
    - [`MapperUnitTestTemplate.md`](arch-testing-strategies/assets/MapperUnitTestTemplate.md)
    - [`MockkInteractionUnitTestTemplate.md`](arch-testing-strategies/assets/MockkInteractionUnitTestTemplate.md)
  - Layer 2 (ViewModel Coroutines)
    - [`ViewModelCoroutinesTestTemplate.md`](arch-testing-strategies/assets/ViewModelCoroutinesTestTemplate.md)
    - [`ViewModelCoroutinesTestStaleWhileRevalidateTemplate.md`](arch-testing-strategies/assets/ViewModelCoroutinesTestStaleWhileRevalidateTemplate.md)
    - [`MainDispatcherRuleTemplate.md`](arch-testing-strategies/assets/MainDispatcherRuleTemplate.md)
    - [`FakeFooItemsRepositoryTemplate.md`](arch-testing-strategies/assets/FakeFooItemsRepositoryTemplate.md)
  - Layer 3 (Robolectric Storage)
    - [`RoomDaoRobolectricTestTemplate.md`](arch-testing-strategies/assets/RoomDaoRobolectricTestTemplate.md)
    - [`SyncWorkerRobolectricTestTemplate.md`](arch-testing-strategies/assets/SyncWorkerRobolectricTestTemplate.md)
  - Layer 4 (Compose UI & Screenshot)
    - [`ComposeUiTestTemplate.md`](arch-testing-strategies/assets/ComposeUiTestTemplate.md)
    - [`ComposeUiTestStaleWhileRevalidateTemplate.md`](arch-testing-strategies/assets/ComposeUiTestStaleWhileRevalidateTemplate.md)
  - Layer 5 (E2E Instrumentation)
    - [`NavigationE2ETestTemplate.md`](arch-testing-strategies/assets/NavigationE2ETestTemplate.md)
  - Test Scaffolding Prompts
    - [`TestScaffoldingPromptTemplate.md`](arch-testing-strategies/assets/TestScaffoldingPromptTemplate.md)
- `:app`
  - Navigation Host & Root Assembly
    - [`NavHostNestedNavGraphTemplate.md`](app-navigation/assets/NavHostNestedNavGraphTemplate.md)
    - [`DetailViewModelSavedStateTemplate.md`](app-navigation/assets/DetailViewModelSavedStateTemplate.md)
    - [`detailDeepLinkTemplate.md`](app-navigation/assets/detailDeepLinkTemplate.md)
    - [`bottomNavLaunchSingleTopRestoreStateTemplate.md`](app-navigation/assets/bottomNavLaunchSingleTopRestoreStateTemplate.md)
    - [`AppNavComposableTemplate_Navigation3.md`](app-navigation/assets/AppNavComposableTemplate_Navigation3.md)
    - [`Nav3ModularHiltInstallerTemplate.md`](app-navigation/assets/Nav3ModularHiltInstallerTemplate.md)
    - [`Nav3DeepLinkTemplate.md`](app-navigation/assets/Nav3DeepLinkTemplate.md)
    - [`AppNavComposableTemplate_Navigation2.md`](app-navigation/assets/AppNavComposableTemplate_Navigation2.md)
    - [`AppNavComposableTemplate_Scaffold.md`](app-navigation/assets/AppNavComposableTemplate_Scaffold.md)
    - [`AndroidEntryPointTemplate_MainActivity.md`](arch-hilt-dependency-injection/assets/AndroidEntryPointTemplate_MainActivity.md)
    - [`AppAndroidEntryPointTemplate_MainActivity.md`](arch-hilt-dependency-injection/assets/AppAndroidEntryPointTemplate_MainActivity.md)
- `arch-template-driven-agent-framework`
  - Agent Prompts & Configs
    - [`FeatureScaffoldingPromptTemplate.md`](arch-template-driven-agent-framework/assets/FeatureScaffoldingPromptTemplate.md)
    - [`ArchitectureVerificationPromptTemplate.md`](arch-template-driven-agent-framework/assets/ArchitectureVerificationPromptTemplate.md)
    - [`SemanticKernelSkillConfigTemplate.md`](arch-template-driven-agent-framework/assets/SemanticKernelSkillConfigTemplate.md)
- `arch-multi-module-project-structure`
  - Multi-Module Project Structure Trees
    - [`MultiModuleProjectStructureTemplate_Pattern1_Shared-FooItemsRepository.md`](arch-multi-module-project-structure/assets/MultiModuleProjectStructureTemplate_Pattern1_Shared-FooItemsRepository.md) (Pattern 1)
    - [`MultiModuleProjectStructureTemplate_Pattern2_Separate-FooDetailItemsRepository.md`](arch-multi-module-project-structure/assets/MultiModuleProjectStructureTemplate_Pattern2_Separate-FooDetailItemsRepository.md) (Pattern 2)
- `build-gradle-kts`
  - Build Script & Version Catalog Templates
    - [`libs_versions_toml_template.md`](build-gradle-kts/assets/libs_versions_toml_template.md)
    - [`app_build_gradle_kts_template.md`](build-gradle-kts/assets/app_build_gradle_kts_template.md)
    - [`project_build_gradle_kts_template.md`](build-gradle-kts/assets/project_build_gradle_kts_template.md)
- `arch-mobile-system-design`
  - System Design Docs
    - [`ReturnZero_App-Template_First-Principles.md`](arch-mobile-system-design/assets/ReturnZero_App-Template_First-Principles.md)

