# Architecture: Unidirectional Data Flow (UDF)
Unidirectional Data Flow (UDF) structures state management across three client layers (UI, Domain, and Data). State flows upward from local Room SQLite tables through reactive flows, while user actions flow downward from composable event callbacks to domain mutations.

---

## Component Overview

| Attribute | Specification |
| :--- | :--- |
| **Layer & Scope** | Architecture & Presentation (`:feature:*`, `:core:*`) |
| **Primary API** | `StateFlow<UiState>`, Hoisted Lambdas, `WhileSubscribed(5_000)` |
| **Key Collaborators** | ViewModels, Screens, UseCases, Repositories |

---

## Public API

| Direction | Layer Flow | Mechanism | Concurrency / Threading | Description |
| :--- | :--- | :--- | :--- | :--- |
| **Events Down** | Screen -> Route -> ViewModel | Lambdas `(String) -> Unit` | Main Thread | User gestures hoisted upwards without passing ViewModel down. |
| **Intents Down** | ViewModel -> UseCase / Repo | Suspend Functions / UseCase `invoke()` | `Dispatchers.Main` -> `Dispatchers.IO` | User intents trigger business validation and repository mutations. |
| **Data Up** | Room / L2 -> Repository -> L1 | Cold `Flow` -> Hot `StateFlow` | `Dispatchers.IO` | Database invalidation automatically updates hot mirror. |
| **State Up** | ViewModel -> Screen | `StateFlow<UiState>` | Main (`collectAsStateWithLifecycle`) | Immutable LCE state renders UI purely and declaratively. |

---

## Data Models & Schema

### `FooListUiState` (`UI State LCE Pattern`)
*Sealed hierarchy providing mutually exclusive states for declarative UI rendering.*

| State Variant | Kotlin Type | Payload Fields | UI Behavior |
| :--- | :--- | :--- | :--- |
| `Loading` | `data object` | None | Displays centered `CircularProgressIndicator`. |
| `Success` | `data class` | `items: List<FooItem>` | Renders `LazyColumn` with stable item keys and interaction handlers. |
| `Error` | `data class` | `@StringRes val messageRes: Int` | Renders `ErrorState` container with localized error resource and retry button. |

---

## Mobile Client Layer Architecture
Following clean architecture and modularization guidelines for Android, the mobile client `feature` modules are divided into three layers, each with one area of concern:

1. **UI Layer (`:feature:*-ui`)**: Jetpack Compose screens and `ViewModel` state holders. Screens observes state flows, render a `UiState`, and hoist user action callbacks.
2. **Domain Layer (`:feature:*-api`)**: Pure Kotlin JVM use cases encapsulating business logic, state reducers, and domain models with zero Android framework dependencies. Example business logic includes not allowing _start purchase_ if cart is empty, what a "saved" article means.
3. **Data Layer (`:feature:*-data`)**: Repository implementations of local SQLite database (Room) and network `RemoteDataSource` into a single source of truth. Public APIs are Kotlin Flows and suspend functions.

## Unidirectional Data Flow
State management follows a strict unidirectional data flow (see [Return Zero Layer Enforcement](https://returnzero.dev/study/mobile/design/android-app-template#dd1)):
- **User Actions Flow Down**: Composables emit user actions (e.g. click, scroll, refresh) to the ViewModel via lambda parameters without direct repository access.
- **State Flows Up**: Repositories and UseCases expose immutable `Flow` streams that reduce into mutually exclusive `UIState` models.
- **Stateless Screens as Pure Functions**: Composables render state deterministically as pure functions of `UIState`, making them easy to preview and test in isolation, and more likely to be free of side effects.
- **Single Responsibility & Ownership**: Each layer owns its state transitions, eliminating bidirectional mutations and cross-boundary leaks, whose side effects are the source of bugs.

### Mermaid
AI Agents can read the Mermaid JS [flowchart_app_three_layer.md](../assets/flowchart_app_three_layer.md).
If something is unclear, read the png image in the next section.

### Image
![ReturnZero_App-Template_L4_DD1_Unidirectional-Data-Flow.png](../assets/ReturnZero_App-Template_L4_DD1_Unidirectional-Data-Flow.png)

### Implementation Patterns & Templates

- **UiState Sealed Hierarchy**: [`FooUiStateTemplate.md`](../assets/FooUiStateTemplate.md) — Canonical Loading-Content-Error (LCE) state machine.
- **ViewModel UDF Implementation**: [`FooListViewModelTemplate_MVVM.md`](../assets/FooListViewModelTemplate_MVVM.md) — Exposes `uiState: StateFlow` using `WhileSubscribed(5_000)`, triggers a guarded non-blocking `RefreshFooItemsUseCase()` in `.onStart`, and maps domain streams.
- **Stateful Screen Container**: [`FooListScreenTemplate_MVVM.md`](../assets/FooListScreenTemplate_MVVM.md) — Injects ViewModel, collects state via `collectAsStateWithLifecycle()`, and binds callbacks.
- **Stateless Content Composable**: [`FooListContentTemplate.md`](../assets/FooListContentTemplate.md) — Pure visual function dispatching to Loading, Error, or Feed content.
- **Feed List & Item Cards**: [`FooListTemplate_MVVM.md`](../assets/FooListTemplate_MVVM.md) and [`FooListItemTemplate_MVVM.md`](../assets/FooListItemTemplate_MVVM.md) — LazyColumn feed with stable item keys and engagement callbacks.
- **Layer Flowchart**: [`flowchart_app_three_layer.md`](../assets/flowchart_app_three_layer.md) — Visual Mermaid diagram of the three client layers.

---

## Architectural Rules & Guardrails

### 1. Events Flow Down, State Flows Up
Composables never invoke business operations directly or mutate ViewModel fields. Instead, screens hoist events as lambdas (`onLikeClick: (String) -> Unit`), while ViewModels emit immutable `UiState` streams that drive screen composition.

### 2. Screen is a Pure Function
The definition of a pure function is a function that defines all of its input parameters and does not use global state. The goal is to avoid unintended side effects. Given an immutable `fooListUiState`, `FooListScreen` will aways render the same UI without side effects. User interaction side-effects (such as navigation or snackbars) are hoisted to stateful `FooRoute` route Composable wrappers.

### 3. Recomposition Scoping with Stable Keys
Always provide stable identifiers (`key = { it.id }`) inside `LazyColumn` items DSL. When an item is updated, Compose skips recomposition for all unaffected rows, ensuring smooth 60fps / 120fps scrolling.

### 4. Lazy Non-Blocking Initial Refresh via `.onStart`
Trigger one-shot initial network refreshes lazily inside `.onStart` via `viewModelScope.launch { refreshFooItems() }` guarded by `initialRefresh`. Launching asynchronously lets Room/L1 cache emissions render immediately (<100ms), while the guard prevents redundant network fetches after `WhileSubscribed(5_000)` restarts.

---

## Anti-Patterns & Pitfalls

| Anti-Pattern | Why It Fails | Canonical Remediation |
| :--- | :--- | :--- |
| **Two-Way Binding to ViewModels** | Allows UI composables to mutate state directly, breaking state determinism and replayability. | Pass immutable `StateFlow<UiState>` up and lambda callbacks down. |
| **Passing ViewModel into Leaf Composables** | Tightly couples leaf widgets to Android ViewModel runtime; breaks Studio Previews. | Hoist state to `*Screen`; pass only domain entities or primitive lambdas down. |
| **Missing Stable Keys in Lazy Lists** | Triggers full-list recomposition on single-item updates, dropping frames. | Always supply `key = { it.id }` in `items()` blocks. |
| **Catching Exceptions inside UI Composables** | Hides failure states and leads to silent UI freeze bugs. | Catch and map errors in Repository/ViewModel; model failures via `UiState.Error`. |
| **Blocking `.onStart` or Eager `init` Refresh** | Calling `suspend refresh()` directly inside `.onStart` blocks cached emissions; calling it in `init` fires eagerly before UI collection. | Launch `RefreshFooItemsUseCase()` asynchronously via `viewModelScope.launch` inside `.onStart` with an `initialRefresh` guard. |

---

## Implementation Patterns & Templates
- [FooListScreenTemplate_MVVM.md](../assets/FooListScreenTemplate_MVVM.md)
- [FooListViewModelTemplate_MVVM.md](../assets/FooListViewModelTemplate_MVVM.md)
- [FooListTemplate_MVVM.md](../assets/FooListTemplate_MVVM.md)
- [FooListItemTemplate_MVVM.md](../assets/FooListItemTemplate_MVVM.md)
- [FooListContentTemplate.md](../assets/FooListContentTemplate.md)
- [FooUiStateTemplate.md](../assets/FooUiStateTemplate.md)
- [flowchart_app_three_layer.md](../assets/flowchart_app_three_layer.md)

---

## References
- [documentation.md](../../ui-screen/references/documentation.md)
- [documentation.md](../../ui-viewmodel/references/documentation.md)
- [WhyCallRefreshInFlowOnStart.md](../../ui-viewmodel/references/WhyCallRefreshInFlowOnStart.md)
- [documentation.md](../../domain-usecase/references/documentation.md)
- [documentation.md](../../data-repository/references/documentation.md)

---

## Documentation Web Links
- https://returnzero.dev/study/mobile/design/android-app-template#dd1
- https://returnzero.dev/study/mobile/concepts/architecture#mvvm
- https://returnzero.dev/study/mobile/concepts/state-management#state-hoisting-in-practice

---

## Dependencies
- `androidx.compose.ui:ui`
- `androidx.compose.material3:material3`
- `androidx.lifecycle:lifecycle-runtime-compose`
- `androidx.lifecycle:lifecycle-viewmodel-compose`
