# ViewModel State Combining: Practical Tips & Gotchas

When a ViewModel combines reactive domain streams (e.g., `observeFooItemsUseCase()`) with ephemeral UI-only state held in private `MutableStateFlow` fields via `combine(...)` and `.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), ...)`, follow these guidelines to avoid scaling issues, concurrency bugs, and unnecessary boilerplate.

---

## 1. Group Multiple Local Flags into One Private State Holder

Kotlin's typed `combine(...)` overloads support up to **5 upstream flows**; beyond 5 flows, `combine` falls back to an untyped `Array<Any?>` lambda that requires unsafe casts.

Once a ViewModel manages 3 or more local UI fields (such as `query`, `isRefreshing`, `selectedFilter`, or `errorRes`), bundle them into a single private `data class` backed by one `MutableStateFlow`:

```kotlin
private data class LocalState(
    val query: String = "",
    val isRefreshing: Boolean = false,
    @StringRes val errorRes: Int? = null,
)

private val _localState = MutableStateFlow(LocalState())

val uiState: StateFlow<FooListUiState> = combine(
    observeFooItemsUseCase(),
    _localState,
) { dbResult, local ->
    when (dbResult) {
        is Result.Success -> {
            val filtered = if (local.query.isBlank()) {
                dbResult.data
            } else {
                dbResult.data.filter { it.title.contains(local.query, ignoreCase = true) }
            }
            if (filtered.isEmpty() && local.errorRes != null) {
                FooListUiState.Error(local.errorRes)
            } else {
                FooListUiState.Success(filtered)
            }
        }
        is Result.Error -> FooListUiState.Error(local.errorRes ?: dbResult.error.toStringRes())
    }
}.stateIn(
    scope = viewModelScope,
    started = SharingStarted.WhileSubscribed(5_000),
    initialValue = FooListUiState.Loading,
)

fun onSearchQueryChanged(query: String) {
    _localState.update { it.copy(query = query) }
}
```

Keeping `combine(...)` to 2–3 typed inputs preserves compile-time type safety and makes state transitions easy to read and test.

---

## 2. Use `.update { ... }` for Read-Modify-Write Transitions

Avoid reading `.value` and assigning back when the next value depends on the current state:

```kotlin
// Avoid: non-atomic read-then-write
_localState.value = _localState.value.copy(isRefreshing = true)

// Prefer: atomic compare-and-set update
_localState.update { it.copy(isRefreshing = true) }
```

`MutableStateFlow.update { ... }` uses a compare-and-set loop, preventing lost updates if two coroutines update different fields of `_localState` concurrently (e.g., a refresh completing while the user types a search query).

It is also the safe way to clear transient one-time UI state conditionally—for example, clearing a snackbar message only if its ID matches the message that was just dismissed (see [snackbar_user_message_pattern.md](snackbar_user_message_pattern.md), [FooListViewModelTemplate.md](../assets/FooListViewModelTemplate.md), and [FooListPullToRefreshViewModelTemplate.md](../assets/FooListPullToRefreshViewModelTemplate.md)):

```kotlin
fun onSnackbarMessageShown(messageId: Long) {
    userMessage.update { current ->
        if (current?.id == messageId) null else current
    }
}
```

---

## 3. Initial Emissions & `combine` Startup Behavior

`combine(...)` does **not** emit its first transformed value until **every** upstream flow has emitted at least one item:

- **`MutableStateFlow` inputs never stall `combine`:** Because every `MutableStateFlow` requires an initial value at construction, it emits immediately upon subscription.
- **Cold domain streams determine initial loading duration:** While `observeFooItemsUseCase()` is awaiting its first Room/L1 emission, `.stateIn(scope = viewModelScope, started = SharingStarted.WhileSubscribed(5_000), initialValue = FooListUiState.Loading)` emits `FooListUiState.Loading`.
- **Beware flows without an initial value:** Never pass a `SharedFlow(replay = 0)` or a cold stream that may never emit into `combine(...)` without `.onStart { emit(defaultValue) }`, or `uiState` will remain stuck on `initialValue` indefinitely.
- **Launch initial refreshes asynchronously inside `.onStart`:** When triggering a one-shot `Refresh*UseCase()` on first subscription, wrap it in `viewModelScope.launch { ... }` with a `private var initialRefresh = true` guard (as in [FooListViewModelTemplate_MVVM.md](../../arch-mobile-client-unidirectional-data-flow/assets/FooListViewModelTemplate_MVVM.md) and [FooListViewModelTemplate.md](../assets/FooListViewModelTemplate.md); see [WhyCallRefreshInFlowOnStart.md](WhyCallRefreshInFlowOnStart.md)). Calling a `suspend` fetch directly inside `.onStart` blocks cached Room/L1 emissions, while omitting the guard causes redundant network calls on every >5s `WhileSubscribed(5_000)` background restart.

---

## 4. When Not to Use `combine`

Use `combine(...) + stateIn(...)` only when the ViewModel observes at least one reactive stream from the domain/data layer (e.g., Room/L1 repository flows or `NetworkObserver`).

If a screen has **no reactive upstream `Flow`**—and its state changes solely in response to one-shot `suspend` calls (such as login, registration, or checkout submission)—a plain private `MutableStateFlow` exposed via `.asStateFlow()` is simpler and avoids unnecessary `combine` machinery (see [LoginViewModelTemplate.md](../assets/LoginViewModelTemplate.md)):

```kotlin
private val _state = MutableStateFlow(LoginUiState())
val state: StateFlow<LoginUiState> = _state.asStateFlow()
```

### Decision Matrix

| Screen Pattern | State Inputs | Recommended ViewModel Pattern | Reference Template |
| :--- | :--- | :--- | :--- |
| **Pure reactive stream** | Single domain `Flow` | `.map { ... }.onStart { ... }.stateIn(viewModelScope, WhileSubscribed(5_000), Loading)` | [FooListViewModelTemplate_MVVM.md](../../arch-mobile-client-unidirectional-data-flow/assets/FooListViewModelTemplate_MVVM.md) |
| **Reactive stream + 1–2 local flags** | Domain `Flow` + 1–2 `MutableStateFlow`s | `combine(domainFlow, _flag) { ... }.stateIn(WhileSubscribed(5_000))` | [FooListViewModelTemplate.md](../assets/FooListViewModelTemplate.md) |
| **Reactive stream + 3+ local fields** | Domain `Flow` + bundled `LocalState` | `combine(domainFlow, _localState) { ... }.stateIn(WhileSubscribed(5_000))` | [FooListPullToRefreshViewModelTemplate.md](../assets/FooListPullToRefreshViewModelTemplate.md) |
| **One-shot transactional screen** | Suspend calls only (no reactive `Flow`) | Private `MutableStateFlow` + `.asStateFlow()` + `.update { ... }` | [LoginViewModelTemplate.md](../assets/LoginViewModelTemplate.md) |

---

## References
- [ViewModel Reference Documentation](documentation.md)
- [Why Call Refresh in Flow.onStart](WhyCallRefreshInFlowOnStart.md)
- [Return Zero UserMessage Pattern](snackbar_user_message_pattern.md)
- [FooListViewModelTemplate.md](../assets/FooListViewModelTemplate.md)
- [FooListPullToRefreshViewModelTemplate.md](../assets/FooListPullToRefreshViewModelTemplate.md)
- [LoginViewModelTemplate.md](../assets/LoginViewModelTemplate.md)
- [FooListViewModelTemplate_MVVM.md](../../arch-mobile-client-unidirectional-data-flow/assets/FooListViewModelTemplate_MVVM.md)
