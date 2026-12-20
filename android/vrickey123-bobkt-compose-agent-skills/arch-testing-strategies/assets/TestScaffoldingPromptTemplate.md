# Test Scaffolding Prompt Template (5-Layer Test Pyramid)

This asset provides standardized, battle-tested prompt templates for AI coding agents (Claude Code, Antigravity, GitHub Copilot, AutoGen, Semantic Kernel) to deterministically scaffold tests at each level of the Return Zero 5-Layer Test Pyramid aligned with the official [Android Testing Strategies](https://developer.android.com/training/testing/fundamentals/strategies).

---

## 1. Official Android Testing Strategy Matrix

| Category    | Subject             | Runtime | Test Runner                 | Directory     | Prompt                                                                            |
|-------------|---------------------|---------|-----------------------------|---------------|-----------------------------------------------------------------------------------|
| Application | `AppNav`            | Android | AndroidJUnit4               | `androidTest` | Scaffold an AppNav E2E instrumentation test with bobkt templates.                 |
| Feature     | `FooScreen`         | Android | AndroidJUnit4               | `androidTest` | Scaffold an ArticleScreen Compose UI test with bobkt templates.                   |
| Feature     | `FooSyncWorker`     | JVM     | AndroidJUnit4 (Robolectric) | `test`        | Scaffold an ArticleSyncWorker Robolectric test with bobkt templates.              |
| Component   | `FooListItemCard`   | Android | AndroidJUnit4               | `androidTest` | Scaffold an ArticleListItemCard Compose UI test with bobkt templates.             |
| Component   | `FooItemEntityDao`  | JVM     | AndroidJUnit4 (Robolectric) | `test`        | Scaffold an ArticleItemEntityDao Robolectric test with bobkt templates.           |
| Component   | `FooViewModel`      | JVM     | JUnit4                      | `test`        | Scaffold an ArticleListViewModel coroutines test with bobkt templates.            |
| Unit        | `FooMapper`         | JVM     | JUnit4                      | `test`        | Scaffold an ArticleMapper unit test with bobkt templates.                         |
| Unit        | `FooUseCase`        | JVM     | JUnit4                      | `test`        | Scaffold an ArticleUseCase unit test with bobkt templates.                        |

---

## 2. Multi-Layer Prompt Invocation Directory

### Layer 1: Pure JVM Unit Tests (`<10ms`, Plain Host JVM, zero Android SDK)

#### Interactor / Business Logic UseCase Test
```markdown
Scaffold an {{$featureNamePascal}}UseCase unit test (`Perform{{$featureNamePascal}}ActionUseCaseTest`) under package `{{$packageRoot}}.api.usecase` using `arch-testing-strategies/assets/PerformActionUseCaseUnitTestTemplate.md` and `Fake{{$featureNamePascal}}ItemsRepository`. Validate input boundaries, payload character limits, and repository delegation in under 10ms with zero Android platform imports.
```

#### Three-Model Layout Mapper Test
```markdown
Scaffold an {{$featureNamePascal}}ItemMapper unit test (`{{$featureNamePascal}}ItemMapperTest`) under package `{{$packageRoot}}.data.mapper` using `arch-testing-strategies/assets/MapperUnitTestTemplate.md`. Assert lossless two-way mapping between `Network{{$featureNamePascal}}Item`, `{{$featureNamePascal}}ItemEntity`, and `{{$featureNamePascal}}Item`.
```

#### MockK Side-Effect & Interaction Test
```markdown
Scaffold an {{$featureNamePascal}} engagement telemetry interaction test (`Track{{$featureNamePascal}}EngagementUseCaseTest`) under package `{{$packageRoot}}.api.usecase` using `arch-testing-strategies/assets/MockkInteractionUnitTestTemplate.md`. Use MockK (`mockk()`, `slot<T>()`, `coEvery`, `coVerify`) to assert that user interactions record structured analytics payloads.
```

---

### Layer 2: ViewModel & Coroutine State Tests (`<50ms`, Plain Host JVM, StandardTestDispatcher)

#### ViewModel Coroutines & StateFlow Test
```markdown
Scaffold an {{$featureNamePascal}}ListViewModel coroutines and StateFlow test (`{{$featureNamePascal}}ListViewModelTest`) under package `{{$packageRoot}}.ui` using `arch-testing-strategies/assets/ViewModelCoroutinesTestTemplate.md`. Bind `MainDispatcherRule`, execute within `runTest`, and use `kotlinx-coroutines-test` (`backgroundScope` + `UnconfinedTestDispatcher`) with `advanceUntilIdle()` to assert LCE state transitions and WhileSubscribed(5_000) debounce behavior.
```

---

### Layer 3: Robolectric Local Storage Tests (`50–200ms`, Shadowed Android JVM, SQLite C-Bindings)

#### Room SQLite DAO Storage Test
```markdown
Scaffold an {{$featureNamePascal}}ItemEntityDao local storage test (`{{$featureNamePascal}}ItemEntityDaoRobolectricTest`) under package `{{$packageRoot}}.data.local` using `arch-testing-strategies/assets/RoomDaoRobolectricTestTemplate.md`. Run with `@RunWith(AndroidJUnit4::class)` against an in-memory Room SQLite database on the host JVM, validating queries, `@UpsertAll`, and cold Flow emissions.
```

#### WorkManager Background Outbox Sync Test
```markdown
Scaffold an {{$featureNamePascal}}SyncWorker background outbox sync test (`{{$featureNamePascal}}SyncWorkerRobolectricTest`) under package `{{$packageRoot}}.data.worker` using `arch-testing-strategies/assets/SyncWorkerRobolectricTestTemplate.md`. Use `TestListenableWorkerBuilder` and `WorkManagerTestInitHelper` to verify outbox queue draining on success and retry backoff on network failures.
```

---

### Layer 4: Compose UI & Screenshot Tests (`100–500ms`, Device / `src/androidTest`)

#### Compose Semantics & Interaction Test (`src/androidTest`)
```markdown
Scaffold an {{$featureNamePascal}}ListItemCard Compose UI test (`{{$featureNamePascal}}ListItemCardComposeTest`) in `src/androidTest` under package `{{$packageRoot}}.ui` using `arch-testing-strategies/assets/ComposeUiTestTemplate.md`. Use `@RunWith(AndroidJUnit4::class)` and `createComposeRule()` to assert semantics tree text nodes, accessibility content descriptions, and click interaction callbacks.
```

#### Official Compose Preview Screenshot Testing
> [!NOTE]
> For Compose Preview Screenshot Testing with Test Suites, refer to the official Android documentation:
> https://developer.android.com/studio/preview/compose-screenshot-testing-with-testsuites
> Or install the official Android `testing-setup` skill:
> `android skills add testing-setup`

---

### Layer 5: End-to-End Instrumentation Integration Tests (`2–10s`, Emulator / GMD)

#### Navigation & Full Activity E2E Test
```markdown
Scaffold an {{$featureNamePascal}}ListNavigation end-to-end instrumentation test (`{{$featureNamePascal}}ListNavigationE2ETest`) under package `com.example.fooapp.test.e2e` using `arch-testing-strategies/assets/NavigationE2ETestTemplate.md`. Configure `@HiltAndroidTest` with rule ordering (`order = 0` for `HiltAndroidRule`, `order = 1` for `createAndroidComposeRule<MainActivity>()`), replace the network data source using `@TestInstallIn`, and assert full user navigation from list to detail screen and back.
```

---

## 3. Five-Layer Prompt & Template Substitution Table

| Pyramid Layer | Invocation Target | Canonical Prompt | Canonical Foo Template | Target Class Output | Execution Environment |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Layer 1: Pure JVM Unit** | UseCase Validation | *"Scaffold an {{$featureNamePascal}}UseCase unit test with bobkt templates."* | `PerformActionUseCaseUnitTestTemplate.md` | `Perform{{$featureNamePascal}}ActionUseCaseTest.kt` | Plain JVM (`< 10ms`) |
| **Layer 1: Pure JVM Unit** | DTO / Entity Mapper | *"Scaffold an {{$featureNamePascal}}Mapper unit test with bobkt templates."* | `MapperUnitTestTemplate.md` | `{{$featureNamePascal}}ItemMapperTest.kt` | Plain JVM (`< 5ms`) |
| **Layer 1: Pure JVM Unit** | MockK Interaction | *"Scaffold an {{$featureNamePascal}} engagement telemetry interaction test with bobkt templates."* | `MockkInteractionUnitTestTemplate.md` | `Track{{$featureNamePascal}}EngagementUseCaseTest.kt` | Plain JVM (`< 10ms`) |
| **Layer 2: ViewModel Coroutines** | ViewModel StateFlow | *"Scaffold an {{$featureNamePascal}}ListViewModel coroutines test with bobkt templates."* | `ViewModelCoroutinesTestTemplate.md` | `{{$featureNamePascal}}ListViewModelTest.kt` | Plain JVM (`< 50ms`) |
| **Layer 3: Robolectric Storage** | Room SQLite DAO | *"Scaffold an {{$featureNamePascal}}ItemEntityDao Robolectric test with bobkt templates."* | `RoomDaoRobolectricTestTemplate.md` | `{{$featureNamePascal}}ItemEntityDaoRobolectricTest.kt` | Shadowed JVM (`50–200ms`) |
| **Layer 3: Robolectric Storage** | Outbox Worker | *"Scaffold an {{$featureNamePascal}}SyncWorker Robolectric test with bobkt templates."* | `SyncWorkerRobolectricTestTemplate.md` | `{{$featureNamePascal}}SyncWorkerRobolectricTest.kt` | Shadowed JVM (`50–150ms`) |
| **Layer 4: Compose UI** | Compose Semantics | *"Scaffold an {{$featureNamePascal}}Compose UI test with bobkt templates."* | `ComposeUiTestTemplate.md` | `{{$featureNamePascal}}ListItemCardComposeTest.kt` | Android (`src/androidTest`) |
| **Layer 5: Instrumentation E2E** | Navigation E2E | *"Scaffold an {{$featureNamePascal}}ListNavigation E2E instrumentation test with bobkt templates."* | `NavigationE2ETestTemplate.md` | `{{$featureNamePascal}}ListNavigationE2ETest.kt` | Emulator / GMD (`2–10s`) |

---

## 4. Parameter Inputs & Substitution Variables

- `{{$featureNamePascal}}`: Concrete PascalCase feature entity (e.g., `Article`, `Podcast`, `Bookmark`).
- `{{$featureNameKebab}}`: Lowercase hyphen-separated feature slug (e.g., `article`, `podcast`, `bookmark`).
- `{{$packageRoot}}`: Target package path (e.g., `com.example.fooapp.feature.article`).
