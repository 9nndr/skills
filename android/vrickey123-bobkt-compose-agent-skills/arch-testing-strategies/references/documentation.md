# Testing Strategies & 5-Layer Test Pyramid (Architecture)

Comprehensive architectural specification and test methodology for modern Android and Kotlin Compose applications, synthesizing the canonical Return Zero 5-layer test pyramid, shift-left testing discipline, coroutines under test, the Meszaros test double taxonomy, official Compose Preview Screenshot Testing, and Gradle Managed Device (GMD) orchestration.

## Component Overview

| Attribute | Specification |
|:---|:---|
| **Layer & Scope** | Architecture / Testing (`src/test` & `src/androidTest` across all modules) |
| **Primary API** | 5-Layer Test Pyramid + Meszaros Double Taxonomy + MockK + Coroutines Test + Robolectric + Compose UI Test |
| **Key Collaborators** | JUnit 4, Google Truth, MockK, Coroutines Test, Robolectric, Compose UI Test, Hilt Testing |

## Public API: Test Drivers & Framework Contracts

| Function / Annotation / Harness | Parameters / Targets | Return Type / Scope | Concurrency / Dispatcher | Description |
|:---|:---|:---|:---|:---|
| **`mockk<T>()`** | `relaxed: Boolean = false`, `vararg moreInterfaces: KClass<*>` | Mock instance `T` | Thread-Safe | **Preferred Mocking Engine** ([MockK](https://github.com/mockk/mockk)). Constructs an idiomatic Kotlin mock proxy capable of intercepting final methods and coroutines. |
| **`coEvery { ... }`** | `stubBlock: suspend () -> T` | `MockKStubScope<T, T>` | Coroutine Scope | Stubs a suspending function call on a MockK mock. Use `returns value` or `just Runs` to specify behavior. |
| **`coVerify { ... }`** | `ordering: Ordering = Ordering.UNORDERED`, `exactly: Int = -1`, `verifyBlock: suspend () -> Unit` | `Unit` | Coroutine Scope | Verifies that suspending calls occurred on MockK mocks matching the specified occurrence count. |
| **`slot<T>()` & `capture(slot)`** | None | `CapturingSlot<T>` | Thread-Safe | Idiomatic Kotlin argument captor capturing method parameters during invocation verification. |
| **`runTest`** | `context: CoroutineContext = EmptyCoroutineContext`, `testBody: suspend TestScope.() -> Unit` | `TestResult` (JVM Unit / Robolectric) | `StandardTestDispatcher` (Virtual Clock) | Executes suspending tests with auto-skipping `delay()`, virtual time advancement, and uncaught coroutine exception tracking. |
| **`backgroundScope`** | `TestScope.backgroundScope: CoroutineScope` | `CoroutineScope` | `UnconfinedTestDispatcher` | CoroutineScope cancelled at test completion; paired with `UnconfinedTestDispatcher` to collect `StateFlow` / `Flow` emissions synchronously. |
| **`MainDispatcherRule`** | `val testDispatcher: TestDispatcher = StandardTestDispatcher()` | `TestWatcher` (JUnit 4 Rule) | Main thread replacement | Swaps `Dispatchers.Main` with a `TestDispatcher` before test execution and resets to platform Main after `@After`. |
| **`createComposeRule()`** | None | `ComposeContentTestRule` | Compose Recomposer Sync | Standalone Compose test rule for composables in `src/androidTest`; exposes `setContent { ... }` and semantics matchers. |
| **`createAndroidComposeRule<A>()`** | Activity class: `Class<A>` | `AndroidComposeTestRule<ActivityScenarioRule<A>, A>` | Activity Lifecycle Sync | Hosts composable within a real `ComponentActivity` or `MainActivity`; used for screen-level and navigation integration tests in `src/androidTest`. |
| **`@TestInstallIn`** | `components: Array<KClass<*>>`, `replaces: Array<KClass<*>>` | Class / Object Annotation | Hilt Compile-Time | Globally replaces a production Hilt module with a test module across the entire test runner process. |
| **`WorkManagerTestInitHelper`** | `context: Context`, `configuration: Configuration` | `Unit` | Synchronous Test Driver | Initializes `WorkManager` with an in-memory executor for synchronous outbox worker execution in tests. |

## Data Models & Test Configurations

### 1. Official Android Testing Strategy Matrix

| Category | Subject | Runtime | Test Runner | Directory | Prompt |
|:---|:---|:---|:---|:---|:---|
| **Application** | `AppNav` | Android | AndroidJUnit4 | `androidTest` | Scaffold an AppNav E2E instrumentation test with bobkt templates. |
| **Feature** | `FooScreen` | Android | AndroidJUnit4 | `androidTest` | Scaffold an ArticleScreen Compose UI test with bobkt templates. |
| **Feature** | `FooSyncWorker` | JVM | AndroidJUnit4 (Robolectric) | `test` | Scaffold an ArticleSyncWorker test with bobkt templates. |
| **Component** | `FooListItemCard` | Android | AndroidJUnit4 | `androidTest` | Scaffold an ArticleListItemCard Compose UI test with bobkt templates. |
| **Component** | `FooItemEntityDao` | JVM | AndroidJUnit4 (Robolectric) | `test` | Scaffold an ArticleItemEntityDao test with bobkt templates. |
| **Component** | `FooViewModel` | JVM | JUnit4 | `test` | Scaffold an ArticleListViewModel coroutines test with bobkt templates. |
| **Unit** | `FooMapper` | JVM | JUnit4 | `test` | Scaffold an ArticleMapper unit test with bobkt templates. |
| **Unit** | `FooUseCase` | JVM | JUnit4 | `test` | Scaffold an ArticleUseCase unit test with bobkt templates. |

### 2. Test Execution Environments across the 5 Layers

| Layer | Primary Target | Execution Environment | Typical Duration | Frameworks & Libraries | Assertion Scope |
|:---|:---|:---|:---|:---|:---|
| **Layer 1: Pure JVM Unit** | Domain Logic & Mappers | Plain JVM (`src/test`) | `< 10 ms` | JUnit 4, Google Truth, AssertK | Pure business rules, UseCase validation, Two-way DTO mappers. |
| **Layer 2: ViewModel Coroutines** | ViewModels & StateFlows | Plain JVM (`src/test`) | `< 50 ms` | `kotlinx-coroutines-test`, `MainDispatcherRule` | `StateFlow<UiState>` emission sequences, `WhileSubscribed(5_000)` debounce, LCE state transitions. |
| **Layer 3: Storage & Workers** | SQLite & Workers | JVM (`src/test`) or Device | `50 – 200 ms` | Robolectric / Room in-memory, WorkManager Test Driver | Room DAOs, SQLite foreign keys, database migrations, Outbox sync workers. |
| **Layer 4: Compose UI & Screenshot** | Visuals & Semantics | Device / GMD (`src/androidTest`) | `100 – 500 ms` | `createComposeRule` / Compose Screenshot Testing | Preview screenshot regression, dark/light theme parity, semantics tree node clicks. |
| **Layer 5: Instrumentation E2E** | Full Navigation & Activity | Emulator / GMD (`src/androidTest`) | `2 – 15 seconds` | AndroidX Test, Android Test Orchestrator, Hilt | Real `MainActivity`, navigation back-stack, system dialogs, inter-module graph integration. |

---

## Compose Screenshot Testing & Skill Reference

For Compose Preview Screenshot testing, refer to the official Android documentation and CLI skills:
- **Official Documentation**: [Compose Screenshot Testing with Test Suites](https://developer.android.com/studio/preview/compose-screenshot-testing-with-testsuites)
- **Official Skill**: Install via `android skills add testing-setup`.

---

## Architectural Rules & Guardrails

1. **Shift-Left Discipline Rule**: Developers and AI coding agents MUST write tests at the lowest feasible pyramid layer. If a state machine can be proven with a Fake Repository on the plain JVM, do NOT write an instrumentation test for it.
2. **Deterministic Time & Dispatcher Invariant**: Code under test MUST NEVER reference static dispatchers (`Dispatchers.IO`, `Dispatchers.Main`) directly. Always inject `CoroutineDispatcher` to allow `StandardTestDispatcher` and `advanceUntilIdle()` to control the execution clock.
3. **Flow State-Faking Rule**: Collaborators that expose `StateFlow` or `Flow` MUST be faked using a working in-memory `MutableStateFlow` container. Mocking `Flow` via MockK stubs causes brittle re-stubbing and fails to simulate asynchronous collection dynamics.
4. **Hermeticity Requirement**: Every test MUST be hermetic. No test may hit live network servers, read the unmocked wall clock, or rely on ambient device locales. Wrap clocks in `java.time.Clock` and pin locales to `Locale.US` and `UTC`.
5. **Hilt Rule Ordering Guardrail**: In instrumentation tests, `HiltAndroidRule` MUST be configured with `order = 0`, and `createAndroidComposeRule` with `order = 1`. Inverting this order launches the activity before Hilt injects dependencies, causing immediate `UninitializedPropertyAccessException` crashes.
6. **Compose UI Test Placement**: All Compose UI and semantics tests using `createComposeRule` MUST be placed in `src/androidTest/` using `@RunWith(AndroidJUnit4::class)`.

## Anti-Patterns

| Anti-Pattern | Why It Fails | Canonical Remediation |
|:---|:---|:---|
| **Hardcoding `Dispatchers.IO` in Logic** | Virtual time in `runTest` cannot intercept hardcoded platform pools; `advanceUntilIdle()` hangs or skips nothing. | Inject `CoroutineDispatcher` via Hilt `@IoDispatcher`; bind `StandardTestDispatcher(testScheduler)` in tests. |
| **Mocking StateFlows with MockK** | Stubs do not emit updates on mutation, fail to simulate backpressure, and miss race conditions in `combine()`. | Use the Meszaros taxonomy: build a stateful `FakeRepository` backed by `MutableStateFlow`. |
| **Inverted Test Pyramid ("Ice Cream Cone")** | Pushing business logic into Layer 5 instrumentation tests makes the CI pipeline slow (40+ mins) and brittle to flakiness. | Shift left: write 70% of tests as Layer 1/2 JVM tests, 20% as Layer 3/4, and reserve Layer 5 for critical paths. |
| **Unordered Test Rules in Hilt** | Declaring `@get:Rule val compose = createAndroidComposeRule()` before `val hilt = HiltAndroidRule()` launches the Activity prior to injection. | Specify explicit rule orders: `@get:Rule(order = 0) val hilt = HiltAndroidRule(this)` and `@get:Rule(order = 1) val compose = ...`. |
| **Non-Hermetic Wall Clock in Tests** | Calling `System.currentTimeMillis()` or `Instant.now()` yields different results based on execution time, breaking assertion diffs. | Inject a `Clock` primitive and bind `Clock.fixed(Instant.parse(...), ZoneOffset.UTC)` in tests. |

## Implementation Patterns & Templates

- [flowchart_five_layer_test_pyramid.md](../assets/flowchart_five_layer_test_pyramid.md) - Mermaid visualization of the 5-layer test pyramid.
- [TestScaffoldingPromptTemplate.md](../assets/TestScaffoldingPromptTemplate.md) - Standardized prompt templates for scaffolding tests across all 5 pyramid layers.
- [PerformActionUseCaseUnitTestTemplate.md](../assets/PerformActionUseCaseUnitTestTemplate.md) - Layer 1 pure JVM unit test for domain interactors.
- [MapperUnitTestTemplate.md](../assets/MapperUnitTestTemplate.md) - Layer 1 pure JVM unit test for Three-Model mappers.
- [MockkInteractionUnitTestTemplate.md](../assets/MockkInteractionUnitTestTemplate.md) - Layer 1 MockK interaction test for telemetry and side-effects.
- [MainDispatcherRuleTemplate.md](../assets/MainDispatcherRuleTemplate.md) - Reusable JUnit 4 test watcher swapping `Dispatchers.Main` with `StandardTestDispatcher`.
- [FakeFooItemsRepositoryTemplate.md](../assets/FakeFooItemsRepositoryTemplate.md) - Working in-memory fake repository backed by `MutableStateFlow`.
- [ViewModelCoroutinesTestTemplate.md](../assets/ViewModelCoroutinesTestTemplate.md) - Layer 2 ViewModel coroutines, virtual clock, and backgroundScope StateFlow tests.
- [ViewModelCoroutinesTestStaleWhileRevalidateTemplate.md](../assets/ViewModelCoroutinesTestStaleWhileRevalidateTemplate.md) - Layer 2 ViewModel tests for discriminated `Live`/`Cached`/`Offline`/`Empty` pull-to-refresh states.
- [RoomDaoRobolectricTestTemplate.md](../assets/RoomDaoRobolectricTestTemplate.md) - Layer 3 headless in-memory Room SQLite DAO queries and Flow observation.
- [FooDetailDaoRobolectricTestTemplate.md](../assets/FooDetailDaoRobolectricTestTemplate.md) - Layer 3 Robolectric Room in-memory SQLite DAO test for Pattern 2 detail queries.
- [FooDetailFakeDaoTestTemplate.md](../assets/FooDetailFakeDaoTestTemplate.md) - Layer 1 fast (<10ms) pure Kotlin Fake DAO unit test.
- [SyncWorkerRobolectricTestTemplate.md](../assets/SyncWorkerRobolectricTestTemplate.md) - Layer 3 Robolectric WorkManager harness test for `@HiltWorker` outbox draining and retry policies using `TestListenableWorkerBuilder`.
- [SyncWorkerFakeTestTemplate.md](../assets/SyncWorkerFakeTestTemplate.md) - Layer 1 fast pure Kotlin fake test for outbox action draining.
- [RetrofitRemoteDataSourceMockWebServerTestTemplate.md](../assets/RetrofitRemoteDataSourceMockWebServerTestTemplate.md) - Layer 1/3 MockWebServer HTTP test for Retrofit client, status codes, and interceptors.
- [FakeRemoteDataSourceTestTemplate.md](../assets/FakeRemoteDataSourceTestTemplate.md) - Layer 1 pure Kotlin Fake `RemoteDataSource` unit test template.
- [ComposeUiTestTemplate.md](../assets/ComposeUiTestTemplate.md) - Layer 4 instrumented Compose UI semantics and node interaction test in `src/androidTest`.
- [ComposeUiTestStaleWhileRevalidateTemplate.md](../assets/ComposeUiTestStaleWhileRevalidateTemplate.md) - Layer 4 instrumented Compose UI test for `FooListStaleWhileRevalidateScreen`.
- [AppThemeComposeTestTemplate.md](../assets/AppThemeComposeTestTemplate.md) - Layer 4 instrumented Compose UI test verifying `AppTheme` dark/light `ColorScheme` selection.
- [NavigationE2ETestTemplate.md](../assets/NavigationE2ETestTemplate.md) - Layer 5 end-to-end integration test with `MainActivity`, `@TestInstallIn`, and rule ordering.

## Automated Verification Scripts

- [verify_skills.py](../scripts/verify_skills.py) - Automated test suite verifying agentskills.io compliance, relative link integrity, Kotlin syntax, README template catalogs, and 5-Layer Test Pyramid architectural rules across all 22 skill modules.
