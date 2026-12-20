# ViewModel (UI)

A [ViewModel](https://developer.android.com/topic/libraries/architecture/viewmodel) serves as the state holder for Jetpack Compose screens and emits immutable `StateFlow<UiState>` models when the backing data changes. Since the `ViewModel` lifecycle is separate from the `Activity`, `UiState` is preserved across Android lifecycle events such as configuration changes (screen rotations).

---

## Component Overview

| Attribute | Specification |
| :--- | :--- |
| **Layer & Scope** | State Management (`:feature:foo-list`, `:feature:foo-detail`) |
| **Primary API** | `FooListViewModel`, `FooDetailViewModel`, `FooDetailPattern2ViewModel` |
| **Key Collaborators** | `ObserveFooItemsUseCase`, `RefreshFooItemsUseCase`, `RefreshFooDetailUseCase`, `PerformFooActionUseCase`, `NetworkObserver`, `SavedStateHandle` |

---

## Public API

| Function / Property | Parameters | Return Type | Concurrency / Dispatcher | Description |
| :--- | :--- | :--- | :--- | :--- |
| `uiState` (`FooListViewModel`) | None | `StateFlow<FooListUiState>` | Hot `StateFlow` (`viewModelScope`) | Exposes current list LCE state; configured with `SharingStarted.WhileSubscribed(5_000)` to preserve state across rotation. |
| `isOffline` (`FooListViewModel`) | None | `StateFlow<Boolean>` | Hot `StateFlow` (`viewModelScope`) | Exposes active connectivity state for non-blocking offline banner (Return Zero DD4). |
| `onRefresh()` (`FooListViewModel`) | None | `Unit` | `viewModelScope.launch` | Triggers head-page refresh via `RefreshFooItemsUseCase`; toggles `isRefreshing` and maps errors via `toStringRes()`. |
| `onLikeClicked()` (`FooListViewModel`) | `itemId: String` | `Unit` | `viewModelScope.launch` | Dispatches optimistic mutation (<16ms) via `PerformFooActionUseCase`. |
| `onSnackbarMessageShown()` (`FooListViewModel`) | `messageId: Long` | `Unit` | Main Thread | Clears consumed `UserMessage` from state after snackbar display. |
| `uiState` (`FooDetailViewModel`) | None | `StateFlow<FooDetailUiState>` | Hot `StateFlow` (`viewModelScope`) | Exposes detail presentation model stream (`FooItemDetail`) combining item and comments (Pattern 1). |
| `uiState` (`FooDetailPattern2ViewModel`) | None | `StateFlow<FooDetailPattern2UiState>` | Hot `StateFlow` (`viewModelScope`) | Exposes full-content detail model stream (`FooDetail`) with polymorphic insets (Pattern 2). |
| `onLikeClicked()` (`FooDetailViewModel`) | None | `Unit` | `viewModelScope.launch` | Dispatches optimistic like action for the current item ID bound via `SavedStateHandle`. |

---

## Data Models & Schema

### `FooListUiState` (`Discriminated Stale-While-Revalidate`)
*Freshness & connectivity hierarchy for pull-to-refresh list screens (`Live`, `Cached`, `Offline`, `Empty`).*

| State Variant / Field | Kotlin Type | Required / Nullable | Default Value | Description |
| :--- | :--- | :--- | :--- | :--- |
| `FooListUiState.Live` | `items: List<FooItem>, snackbarMessage: UserMessage?` | Required / Nullable | `null` | Cached items online without active refresh. |
| `FooListUiState.Cached` | `items: List<FooItem>, refreshing: Boolean, snackbarMessage: UserMessage?` | Required / Nullable | `null` | Cached items displayed during pull-to-refresh revalidation; optional snackbar message. |
| `FooListUiState.Offline` | `items: List<FooItem>, snackbarMessage: UserMessage?` | Required / Nullable | `null` | Cached items offline (never shows spinner); persistent connectivity status uses `OfflineBanner`, while `snackbarMessage` surfaces optional transient action/refresh errors. |
| `FooListUiState.Empty` | `data object` | N/A | — | Empty state when no local cache is available. |

### `FooDetailUiState` (`UI State`)
*LCE hierarchy modeling detail item state (Pattern 1).*

| State Variant / Field | Kotlin Type | Required / Nullable | Default Value | Description |
| :--- | :--- | :--- | :--- | :--- |
| `FooDetailUiState.Loading` | `data object` | N/A | — | State while fetching cached item or comments. |
| `FooDetailUiState.Success.fooItemDetail` | `FooItemDetail` | Required | — | Composite presentation model (`FooItem` + `List<Comment>`). |
| `FooDetailUiState.Error.messageRes` | `@StringRes Int` | Required | — | Localized error resource mapped from `DataError.toStringRes()`. |

### `FooDetailPattern2UiState` (`UI State - Pattern 2`)
*LCE hierarchy modeling full-content detail views with polymorphic insets.*

| State Variant / Field | Kotlin Type | Required / Nullable | Default Value | Description |
| :--- | :--- | :--- | :--- | :--- |
| `FooDetailPattern2UiState.Loading` | `data object` | N/A | — | Initial state while fetching authoritative detail payload from Room/network. |
| `FooDetailPattern2UiState.Success.detail` | `FooDetail` | Required | — | Authoritative full-content entity containing rich insets. |
| `FooDetailPattern2UiState.Error.messageRes` | `@StringRes Int` | Required | — | Localized error resource mapped from `DataError.toStringRes()`. |

---

## Code Example

```kotlin
@HiltViewModel
class FooListViewModel @Inject constructor(
    observeFooItemsUseCase: ObserveFooItemsUseCase,
    private val refreshFooItemsUseCase: RefreshFooItemsUseCase,
    private val performFooActionUseCase: PerformFooActionUseCase,
    networkObserver: NetworkObserver
) : ViewModel() {

    private data class LocalState(val isRefreshing: Boolean = false, val userMessage: UserMessage? = null)
    private val _localState = MutableStateFlow(LocalState())

    val isOffline: StateFlow<Boolean> = networkObserver.isOnline
        .map { !it }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), false)

    val uiState: StateFlow<FooListUiState> = combine(
        observeFooItemsUseCase(), isOffline, _localState
    ) { result, offline, local ->
        when (result) {
            is Result.Success -> when {
                offline -> FooListUiState.Offline(result.data, local.userMessage)
                local.isRefreshing -> FooListUiState.Cached(result.data, refreshing = true, local.userMessage)
                else -> FooListUiState.Live(result.data, local.userMessage)
            }
            is Result.Error -> FooListUiState.Empty
        }
    }.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), FooListUiState.Empty)

    fun onRefresh() { viewModelScope.launch { refreshFooItemsUseCase() } }
    fun onLikeClicked(itemId: String) { viewModelScope.launch { performFooActionUseCase(itemId, FooActionKind.LIKE) } }
}
```

---

## Architectural Rules & Guardrails

### 1. State Preservation via `WhileSubscribed(5_000)`
Always convert cold repository flows to hot `StateFlow` via `.stateIn(scope = viewModelScope, started = SharingStarted.WhileSubscribed(5_000), initialValue = ...)`. The 5,000ms stop timeout prevents upstream teardown during Android configuration changes (such as device rotation) while halting expensive upstream polling if the app is backgrounded. Trigger one-shot initial network refreshes lazily inside `.onStart` via `viewModelScope.launch` with an `initialRefresh` guard so cached Room/L1 items render immediately without blocking.

### 2. Private Mutable, Public Immutable State
Never expose `MutableStateFlow` to the UI tier. Always keep mutable state private (`private val _uiState = MutableStateFlow(...)`) and expose it as an immutable public `val uiState: StateFlow<UiState> = _uiState.asStateFlow()`.

### 3. Main-Safety & Dispatcher Decoupling
ViewModels execute on the main thread by default (`viewModelScope` uses `Dispatchers.Main.immediate`). Heavy computations or IO operations must be delegated to repository or use case layers that switch dispatchers via `withContext(Dispatchers.IO)`.

### 4. Zero Android View / Context References
A ViewModel must **never** hold a reference to an Android `Activity`, `Fragment`, `Context`, `View`, or `Composable`. Storing view references causes memory leaks across configuration changes.

---

## Anti-Patterns & Pitfalls

| Anti-Pattern | Why It Fails | Canonical Remediation |
| :--- | :--- | :--- |
| **Holding Context or View references** | Causes critical memory leaks during configuration changes / rotation. | Pass application context via Hilt `@ApplicationContext` or inject dedicated wrappers. |
| **Exposing MutableStateFlow** | Allows UI composables to mutate state directly, violating Unidirectional Data Flow (UDF). | Expose only read-only `StateFlow<UiState>` via `.asStateFlow()` or `.stateIn()`. |
| **Using `SharingStarted.Eagerly`** | Keeps upstream database and network streams continuously active even when the screen is in the background. | Use `SharingStarted.WhileSubscribed(5_000)`. |
| **Catching `CancellationException`** | Swallowing coroutine cancellation breaks lifecycle cancellation and structured concurrency. | Never swallow `CancellationException`; rethrow it, or use `try / finally` without a broad `catch (e: Exception)` when calling UseCases that return typed `Result`. |
| **Emitting `UserMessage` inside `isOffline.onEach`** | Couples persistent connectivity status to transient snackbar state and introduces side effects into a pure `StateFlow`. | Expose a pure `isOffline: StateFlow<Boolean>` for persistent `OfflineBanner`; reserve `UserMessage` snackbars for short-duration action/refresh errors. |

## Implementation Patterns & Templates
- [FooListViewModelTemplate.md](../assets/FooListViewModelTemplate.md)
- [FooListPullToRefreshViewModelTemplate.md](../assets/FooListPullToRefreshViewModelTemplate.md)
- [FooDetailViewModelTemplate.md](../assets/FooDetailViewModelTemplate.md)
- [FooDetailViewModelTemplate_Pattern2.md](../assets/FooDetailViewModelTemplate_Pattern2.md)
- [LoginViewModelTemplate.md](../assets/LoginViewModelTemplate.md)
- [DataErrorToStringResTemplate.md](../../core-ui/assets/DataErrorToStringResTemplate.md)
- [FooListViewModelTemplate_MVVM.md](../../arch-mobile-client-unidirectional-data-flow/assets/FooListViewModelTemplate_MVVM.md)

## References
- [state_combining_patterns.md](state_combining_patterns.md)
- [WhyCallRefreshInFlowOnStart.md](WhyCallRefreshInFlowOnStart.md)
- [snackbar_user_message_pattern.md](snackbar_user_message_pattern.md)
- [documentation.md](../../arch-mobile-client-unidirectional-data-flow/references/documentation.md)
- [documentation.md](../../ui-screen/references/documentation.md)
- [documentation.md](../../app-navigation/references/documentation.md)

## Documentation Web Links
- https://returnzero.dev/study/mobile/concepts/architecture
- https://returnzero.dev/study/mobile/concepts/state-management
- https://developer.android.com/topic/libraries/architecture/viewmodel
- https://developer.android.com/kotlin/flow/stateflow-and-sharedflow

## Dependencies
- `androidx.lifecycle:lifecycle-viewmodel-ktx`
- `androidx.lifecycle:lifecycle-viewmodel-compose`
- `androidx.hilt:hilt-navigation-compose`
- `com.google.dagger:hilt-android`
