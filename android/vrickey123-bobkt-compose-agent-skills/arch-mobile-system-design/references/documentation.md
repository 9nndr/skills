# Mobile System Design (Architecture)
The app follows [Return Zero's](https://returnzero.dev/study/mobile/design/android-app-template#design)
6-layer offline-first app architecture, where UI observes
uni-directional reactive cache flows.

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

See [6-Layer Architecture Flowchart](../assets/flowchart_mobile_system_desgin_six_layer.md).

## Component Overview

| Attribute | Specification |
|:---|:---|
| **Layer & Scope** | Architecture / High-Level System Design (`:app`, `:feature:*`, `:core:*`) |
| **Primary API** | Clean Architecture 6-Layer hierarchy + UDF + Offline-First SSOT |
| **Key Collaborators** | UI Screen/ViewModel, Domain UseCases, Data Repository, Room DB, WorkManager Outbox, Retrofit REST API |

## Public API

The architectural boundary contracts and data flow directions across the six system layers:

| Layer | Key Components | Data / Event Direction | Contract / Interface | Concurrency / Execution Context |
|:---|:---|:---|:---|:---|
| **1. UI** | `FooListScreen`, `FooDetailScreen`, `FooListViewModel`, `FooDetailViewModel` | Events Down, State Up | Renders `StateFlow<UiState>`, hoists callbacks (`(FooEvent) -> Unit`) | Main Thread / `@Composable` context |
| **2. Domain** | `GetFooItemsUseCase`, `GetFooItemDetailUseCase`, `PerformFooActionUseCase` | Intents Down, Data Up | Pure Kotlin `operator fun invoke(...)`, domain models (`FooItem`, `FooDetail`) | Structured Concurrency (`Dispatchers.Default` or caller) |
| **3. Data** | `FooItemsRepository`, `FooDetailRepository` | Data Up (L1/L2), Writes Down (Outbox) | Exposes `observeItems(): Flow<List<FooItem>>`, `refresh()`, `performAction()` | `CoroutineDispatcher` (`Dispatchers.IO`) |
| **4. Local Storage** | Room `FooItemEntityDao`, `OutboxActionDao`, L1 `StateFlow`, Coil Disk/Memory Cache | Persistence | Room `@Dao` reactive queries (`Flow<List<ItemEntity>>`), atomic transactions | SQLite thread pool (`Dispatchers.IO`) |
| **5. Network** | `RemoteDataSource`, `OutboxDispatcher` (`SyncWorker`), `PushSyncReceiver` | Egress / Ingress | Retrofit interfaces (`getItems()`, `postAction()`), WorkManager worker | OkHttp background thread pool, WorkManager background executor |
| **6. Backend** | REST API (`GET /v1/items`, `POST /v1/actions`), Cloud CDN (Images) | Wire Protocol | JSON wire payloads (`NetworkItemsPage`, `NetworkItem`), HTTP 2xx/4xx/5xx | Server-side execution |

## Data Models & Schema

### Model Separation Across Layer Boundaries

Following Clean Architecture and modularization principles, data models are strictly decoupled across network, storage, and UI. Sharing a single data class introduces tight coupling. An API change could causes breaking changes beyond the network module from database schemas to UI composables.

| Layer | Model Example | Package / Module | Serialization / Framework | Responsibility |
|:---|:---|:---|:---|:---|
| **Network** | `NetworkItem` / `NetworkItemsPage` | `:core:network` | `@Serializable` (Kotlinx Serialization) | Remote wire format mapped from backend endpoints |
| **Local Entity** | `ItemEntity` / `OutboxActionEntity` | `:core:database` | `@Entity` (Room SQLite) | Relational disk representation with migration stability |
| **Domain Model** | `FooItem` / `FooDetail` | `:feature:foo-*-api` | Pure Kotlin data class (`@Immutable`) | Immutable state consumed by ViewModels and Composables |

## Six-Layer System Design

- **Client Presentation & Business Logic**:
  1. **UI**: Jetpack Compose `Screen`s as stateless composables and `ViewModel`s as state holders.
  2. **Domain**: Pure Kotlin `UseCase` classes encapsulating business operations with zero `androidx` dependencies.
  3. **Data**: Repositories arbitrating between local disk storage and network endpoints.
- **Core/Common Platform Infrastructure**:
  4. **Local Storage**: Room SQLite database, Room Outbox, Room `Flow<List<FooItem>>`, DAO queries, in-memory StateFlow caches, and Coil image LRU and disk caches.
  5. **Network**: HTTP clients (OkHttp, RetroFit, Ktor), serialization, and `WorkManager` outbox dispatchers.
  6. **Backend**: REST API, Image CDN image storage, FCM push service.

### Mermaid
AI Agents can read the Mermaid JS [flowchart_mobile_system_desgin_six_layer.md](../assets/flowchart_mobile_system_desgin_six_layer.md).
If something is unclear, read the png image in the next section.

### Image
![ReturnZero_App-Template_L3_High-Level-Design.png](../assets/ReturnZero_App-Template_L3_High-Level-Design.png)

### Happy Path Sequence Diagrams
- [HappyPath1_ColdStartRead.md](../assets/HappyPath1_ColdStartRead.md): Cold start read path (<100ms render, L1/L2 cache + background refresh).
- [HappyPath2_OptimisticMutation.md](../assets/HappyPath2_OptimisticMutation.md): Optimistic write mutation (<16ms tap-to-render, atomic outbox insert + WorkManager drain).
- [HappyPath3_PushSync.md](../assets/HappyPath3_PushSync.md): Silent FCM push trigger invalidating cache without radio polling.

### Lifecycle & Data Flow Walkthrough
Traces the reactive flow from launch through user interaction and background synchronization (see [Return Zero Happy Path Traces](https://returnzero.dev/study/mobile/design/android-app-template#happy-path)):

1. **Cold Start**: The list `ViewModel` requests data through `GetFooItemsUseCase`, observing a cached `Flow` from `FooItemsRepository`.
2. **Immediate Render**: The repository synchronously emits local L1 cache or initial Room L2 records, rendering cached UI in `<100ms`.
3. **Background Fetch**: The repository calls `refresh()` via `RemoteDataSource`. On response, a transaction writes fresh data to the Room SQLite database.
4. **Reactive Re-emission**: Room's database invalidation triggers the observing `Flow`. The ViewModel updates `StateFlow<UiState>`, and Compose re-composes modified items.
5. **Pagination**: As the user scrolls, `RemoteMediator` requests subsequent pages via cursor and appends entries to local storage.
6. **Optimistic Updates**: User interactions, such as liking an item, immediately update local database state and append an outbox entry within a single `@Transaction`.
7. **Background Sync**: `OutboxDispatcher` reads pending records FIFO, makes a network POST request mutation with idempotency keys, and deletes synced rows on `2xx` success responses.
8. **Process Survival**: In-flight changes and local state survive configuration changes and process death via Room and `SavedStateHandle`. The `OutboxDispatcher` runs on next app open to drain any items that haven't been successfully synced.

### Android Imports
| Layer         | Module              | Components                                                           | Android Imports |
|---------------|---------------------|----------------------------------------------------------------------|-----------------|
| UI            | `:feature:baz`      | Compose `Screen`s, `ViewModel`s, `UiState`                           | Yes             |
| Domain        | `:feature:baz-api`  | `UseCase`s, `Repository` interfaces, domain models                   | **No**          |
| Data          | `:feature:baz-data` | `Repository` implementations, DAOs, `RemoteDataSource`, `SyncWorker` | Yes             |
| Core / Common | `:core:*`           | Hilt DI modules, SQLLight, Http Client, utils                        | Yes             |

## Architectural Rules & Guardrails

1. **Single Source of Truth (SSOT)**: The local database (Room L2 backed by in-memory L1) is the sole source of truth for UI data. The UI NEVER observes the network directly.
2. **Strict Downward Dependency Flow**: Upper layers depend on lower layers; lower layers MUST NEVER depend on upper layers.
3. **Pure Kotlin Domain Purity**: The domain layer MUST NOT contain Android framework (`android.*`) imports, UI references, or persistence annotations.
4. **Three-Model Separation**: Models MUST NOT be shared across Network, Storage, and Domain/UI layers. Mappers convert data at layer boundaries.
5. **Atomic Optimistic Updates**: User mutations MUST immediately update local storage (L2/L1) and append a pending outbox row in a single atomic Room transaction (`@Transaction`) before network dispatch.
6. **FIFO Outbox Synchronization**: The `OutboxDispatcher` MUST drain pending outbox actions sequentially in FIFO order, deleting actions on 2xx responses and retrying with exponential backoff on transient errors.
7. **Unidirectional Data Flow (UDF)**: Data flows up via reactive streams (`Flow` / `StateFlow`); events and mutations flow down via function calls.

## Anti-Patterns & Pitfalls

| Anti-Pattern | Why It Fails | Canonical Remediation |
|:---|:---|:---|
| **Model Leaking Across Layers** (using `ItemEntity` or `NetworkItem` directly in UI) | Tight coupling; changes to backend wire contracts or Room schemas break Compose UI layouts and domain logic. | Enforce the Three-Model Layout with explicit bidirectional mappers at the repository layer. |
| **Direct Network-to-UI Observation** (`viewModelScope.launch { api.getItems() }` directly updating UI state) | Fails completely when offline, creates UI flickers during background refresh, and loses local optimistic modifications. | Store API responses into Room L2; expose reactive Room `Flow` to ViewModel via Repository. |
| **Non-Atomic Optimistic Updates** (updating L1 state before Room transaction or omitting Outbox entry) | App crashes or process death before server sync will cause silent data loss and desynchronization between disk, memory, and backend. | Enclose local entity mutation and `OutboxActionEntity` insertion within a single `@Transaction` block in Room. |
| **Blocking Main Thread in Data/Domain Layers** | Calling Room queries or Retrofit calls synchronously on the main thread causes UI frame drops and ANR dialogs. | Execute all disk and network operations on `Dispatchers.IO` via coroutines and suspend functions. |
| **Bypassing Feature API Boundaries** | Direct coupling between feature presentation modules creates circular dependencies and destroys Gradle incremental compilation. | Direct all inter-feature dependencies through pure Kotlin `:feature:*-api` contract modules. |

## Opinionated Design Principles

Follows the KISS principle (keep it simple stupid) by favoring androidx and
default tooling choices.

- **KISS & AndroidX-First**: Official Android Jetpack libraries for Compose,
  ViewModel, Navigation over multi-platform foundation
- **Compile-Time Hilt**: Strict compile-time dependency graph verification over
  Koin runtime reflection.
- **Retrofit + OkHttp**: Proven connection pooling, interceptors, and
  exponential backoff over Ktor.
- **Coil 3**: Native Compose image loading with aspect-ratio reservation (zero
  Cumulative Layout Shift) over Glide.
- **Unidirectional Data Flow (UDF)**: Immutable `UiState` emitted by a ViewModel
  and rendered by Compose. Simple MVVM hoisted event callbacks over MVI.
- **Three-Model Separation**: Distinct models for Network (`Network*`), Room
  (`*Entity`), and Domain (`FooItem`) over one `core:common/FooItem`.
- **MockK-First Mocking**: [MockK](https://github.com/mockk/mockk) is the
  preferred mocking library for Kotlin unit testing over Mockito/Mockito-Kotlin

That is to say that while the right can be useful for multi-platform or certain
Google choices, we favor the left more.

## Implementation Patterns & Templates

- [flowchart_mobile_system_desgin_six_layer.md](../assets/flowchart_mobile_system_desgin_six_layer.md) - Mermaid diagram describing the complete 6-layer architecture.
- [HappyPath1_ColdStartRead.md](../assets/HappyPath1_ColdStartRead.md) - Cold start read sequence diagram.
- [HappyPath2_OptimisticMutation.md](../assets/HappyPath2_OptimisticMutation.md) - Optimistic mutation sequence diagram.
- [HappyPath3_PushSync.md](../assets/HappyPath3_PushSync.md) - Push sync sequence diagram.

## References

| Layer | Component | Reference Documentation |
|:---|:---|:---|
| **UI** | Screen | [ui-screen](../../ui-screen/references/documentation.md) |
| **UI** | ViewModel | [ui-viewmodel](../../ui-viewmodel/references/documentation.md) |
| **UI** | Coil AsyncImage | [ui-coil-asyncimage](../../ui-coil-asyncimage/references/documentation.md) |
| **Domain** | UseCase | [domain-usecase](../../domain-usecase/references/documentation.md) |
| **Data** | Repository | [data-repository](../../data-repository/references/documentation.md) |
| **Data** | Coil ImageLoader | [data-coil-image-loader](../../data-coil-image-loader/references/documentation.md) |
| **Local Storage** | Room Outbox | [core-database-outbox-dao](../../core-database-outbox-dao/references/documentation.md) |
| **Local Storage** | Room FooItemEntityDao | [core-database-item-dao](../../core-database-item-dao/references/documentation.md) |
| **Network** | OutboxDispatcher | [core-outbox-dispatcher](../../core-outbox-dispatcher/references/documentation.md) |
| **Network** | RemoteDataSource | [core-network](../../core-network/references/documentation.md) |
| **Backend** | REST API | [api-rest](../../api-rest/references/documentation.md) |
| **Architecture** | Multi-Module Structure | [arch-multi-module-project-structure](../../arch-multi-module-project-structure/references/documentation.md) |
| **Architecture** | Unidirectional Data Flow | [arch-mobile-client-unidirectional-data-flow](../../arch-mobile-client-unidirectional-data-flow/references/documentation.md) |
| **Architecture** | Error Handling & Connectivity | [arch-error-handling](../../arch-error-handling/references/documentation.md) |
| **Architecture** | Hilt Dependency Injection | [arch-hilt-dependency-injection](../../arch-hilt-dependency-injection/references/documentation.md) |
| **Navigation** | App Navigation | [app-navigation](../../app-navigation/references/documentation.md) |

## Documentation Web Links

- [Return Zero Android App Template: Mobile System Design](https://returnzero.dev/study/mobile/design/android-app-template#design)
- [Return Zero Android App Template: Happy Path Traces](https://returnzero.dev/study/mobile/design/android-app-template#happy-path)
- [Return Zero Architecture: Clean Architecture Layers](https://returnzero.dev/study/mobile/concepts/architecture#clean-architecture-layers)
- [Return Zero Sync: Three-Model Layout & Offline-First](https://returnzero.dev/study/mobile/concepts/offline-first-and-sync#the-three-model-layout)
- [Return Zero Navigation: AppNav & Type-Safe Navigation](https://returnzero.dev/study/mobile/concepts/navigation)

## Dependencies

```toml
# gradle/libs.versions.toml
[libraries]
androidx-compose-bom = { group = "androidx.compose", name = "compose-bom", version.ref = "composeBom" }
androidx-room-runtime = { group = "androidx.room", name = "room-runtime", version.ref = "room" }
androidx-room-ktx = { group = "androidx.room", name = "room-ktx", version.ref = "room" }
retrofit = { group = "com.squareup.retrofit2", name = "retrofit", version.ref = "retrofit" }
retrofit-converter-kotlinx-serialization = { group = "com.squareup.retrofit2", name = "converter-kotlinx-serialization", version.ref = "retrofit" }
okhttp = { group = "com.squareup.okhttp3", name = "okhttp", version.ref = "okhttp" }
androidx-work-runtime-ktx = { group = "androidx.work", name = "work-runtime-ktx", version.ref = "workManager" }
hilt-android = { group = "com.google.dagger", name = "hilt-android", version.ref = "hilt" }
coil-compose = { group = "io.coil-kt.coil3", name = "coil-compose", version.ref = "coil" }
```
