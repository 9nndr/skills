---
name: arch-testing-strategies
description: Implement the 5-layer Android test pyramid across pure JVM unit tests, ViewModel coroutines tests, Robolectric local storage, Compose screenshot tests, and GMD navigation tests.
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-09-15'
  keywords:
  - Testing Strategies
  - Test Pyramid
  - Robolectric
  - Compose Screenshot Testing
  - MockK
  - Coroutines Test
  - Compose UI Test
---

# Architecture: Testing Strategies & 5-Layer Test Pyramid

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| Layer 1: JVM Unit Tests | Pure Kotlin business logic, UseCases, and Three-Model mappers in `src/test` (<10ms). |
| Layer 2: ViewModel Coroutines | StateFlow emissions, `WhileSubscribed(5_000)`, `StandardTestDispatcher`, and `kotlinx-coroutines-test` in `src/test` (<50ms). |
| Layer 3: Storage & Workers | Headless Room SQLite DAOs and WorkManager background sync using Robolectric (`src/test`) or Fake DAOs. |
| Layer 4: Compose UI & Screenshot Testing | Golden preview screenshot tests or Instrumented Compose UI tests in `src/androidTest`. |
| Layer 5: Instrumentation E2E | Real device / GMD navigation flows with Hilt `@TestInstallIn` in `src/androidTest`. |
| Test Doubles Taxonomy | Stateful Fakes (preferred for state/Flows) and MockK (mandatory for interaction verification). |

## Core Rules & Guardrails

1. **Shift-Left Discipline**: Every assertion MUST execute at the lowest, cheapest layer capable of proving correctness.
2. **Pure JVM Isolation (Layer 1)**: Domain UseCases and Mappers compile and execute in `src/test` with zero Android framework dependencies.
3. **Injectable Dispatchers (Layer 2)**: Never hardcode dispatchers; inject and bind `StandardTestDispatcher` via `MainDispatcherRule`.
4. **Fakes for State, MockK for Interactions**: Prefer stateful `MutableStateFlow` Fakes for repositories; use MockK for telemetry and side-effects.
5. **Hilt Rule Ordering (Layer 5)**: In instrumentation tests, `HiltAndroidRule(this)` must have `order = 0` before `createAndroidComposeRule` (`order = 1`).
6. **Directory Placement for Compose UI Tests (`src/androidTest`)**: Instrumented Compose UI & Semantics tests (`createComposeRule`, `createAndroidComposeRule`) MUST be located in `src/androidTest/kotlin/` using `@RunWith(AndroidJUnit4::class)` per official Android Compose testing documentation.
7. **Directory Placement for JVM Unit Tests (`src/test`)**: Pure Kotlin UseCases, Mappers, ViewModels, and Fake DAOs / Fake Data Sources MUST be located in `src/test/kotlin/` using plain JUnit 4 / `kotlinx-coroutines-test` for instant (<10ms) execution.
8. **Official Compose Screenshot Testing**: For Compose Preview Screenshot testing, refer to the official Android documentation (`https://developer.android.com/studio/preview/compose-screenshot-testing-with-testsuites`) or install the official Android `testing-setup` skill (`android skills add testing-setup`). Do not use Paparazzi.

## Code Templates & Assets
- [flowchart_five_layer_test_pyramid.md](assets/flowchart_five_layer_test_pyramid.md): Mermaid diagram of the 5-layer test pyramid.
- [TestScaffoldingPromptTemplate.md](assets/TestScaffoldingPromptTemplate.md): Scaffolding prompt templates across all 5 pyramid layers.
- [PerformActionUseCaseUnitTestTemplate.md](assets/PerformActionUseCaseUnitTestTemplate.md): Layer 1 pure JVM unit test for domain interactors.
- [MapperUnitTestTemplate.md](assets/MapperUnitTestTemplate.md): Layer 1 pure JVM unit test for Three-Model mappers.
- [MockkInteractionUnitTestTemplate.md](assets/MockkInteractionUnitTestTemplate.md): Layer 1 MockK interaction test for telemetry and side-effects.
- [ViewModelCoroutinesTestTemplate.md](assets/ViewModelCoroutinesTestTemplate.md): Layer 2 ViewModel coroutines and `kotlinx-coroutines-test` state tests.
- [ViewModelCoroutinesTestStaleWhileRevalidateTemplate.md](assets/ViewModelCoroutinesTestStaleWhileRevalidateTemplate.md): Layer 2 ViewModel tests for discriminated `Live`/`Cached`/`Offline`/`Empty` pull-to-refresh states.
- [MainDispatcherRuleTemplate.md](assets/MainDispatcherRuleTemplate.md): Reusable JUnit 4 test rule for Coroutine dispatchers.
- [FakeFooItemsRepositoryTemplate.md](assets/FakeFooItemsRepositoryTemplate.md): Stateful fake repository backed by `MutableStateFlow`.
- [RoomDaoRobolectricTestTemplate.md](assets/RoomDaoRobolectricTestTemplate.md): Layer 3 Robolectric test for Room SQLite DAO.
- [SyncWorkerRobolectricTestTemplate.md](assets/SyncWorkerRobolectricTestTemplate.md): Layer 3 Robolectric test for background outbox workers.
- Core Storage & Worker Tests: [FooDetailDaoRobolectricTestTemplate.md](assets/FooDetailDaoRobolectricTestTemplate.md) | [FooDetailFakeDaoTestTemplate.md](assets/FooDetailFakeDaoTestTemplate.md) | [SyncWorkerFakeTestTemplate.md](assets/SyncWorkerFakeTestTemplate.md)
- Core Network Tests: [RetrofitRemoteDataSourceMockWebServerTestTemplate.md](assets/RetrofitRemoteDataSourceMockWebServerTestTemplate.md) | [FakeRemoteDataSourceTestTemplate.md](assets/FakeRemoteDataSourceTestTemplate.md)
- [ComposeUiTestTemplate.md](assets/ComposeUiTestTemplate.md): Layer 4 instrumented Compose UI semantics and node interaction test in `src/androidTest`.
- [ComposeUiTestStaleWhileRevalidateTemplate.md](assets/ComposeUiTestStaleWhileRevalidateTemplate.md): Layer 4 instrumented Compose UI test for `FooListStaleWhileRevalidateScreen`.
- [AppThemeComposeTestTemplate.md](assets/AppThemeComposeTestTemplate.md): Layer 4 instrumented Compose UI test verifying `AppTheme` dark/light `ColorScheme` selection.
- [NavigationE2ETestTemplate.md](assets/NavigationE2ETestTemplate.md): Layer 5 Hilt-instrumented navigation integration test in `src/androidTest`.

## Executable Scripts
- [verify_skills.py](scripts/verify_skills.py): Automated test suite verifying compliance, links, syntax, template catalogs, and architectural rules.

## References
- [Testing Strategies Documentation](references/documentation.md)
- [MockK Kotlin Mocking Library](https://github.com/mockk/mockk)
- [Android Official Testing Strategies](https://developer.android.com/training/testing/fundamentals/strategies)
- [Android Compose Screenshot Testing](https://developer.android.com/studio/preview/compose-screenshot-testing-with-testsuites)

## Trigger Phrases
- "5-layer test pyramid", "MainDispatcherRule", "Robolectric Room test"
- "Compose screenshot test", "MockK unit test", "shift-left testing"
- "src/androidTest Compose UI test", "ComposeUiTestTemplate", "android skills add testing-setup"
