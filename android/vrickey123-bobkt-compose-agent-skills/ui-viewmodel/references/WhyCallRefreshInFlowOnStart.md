# Why Call `refreshFooItemsUseCase()` in `Flow.onStart`

In this repository's offline-first architecture, ViewModels trigger an initial background refresh lazily inside `.onStart { ... }` right before `.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), ...)`. This document explains why `.onStart` is used instead of `init {}` or Composable side effects, and the two rules required to keep cold starts under 100ms.

---

## 1. Why an Explicit Refresh Is Needed

In [OfflineFirstFooItemsRepositoryTemplate.md](../../data-repository/assets/OfflineFirstFooItemsRepositoryTemplate.md), reading and syncing are intentionally separated:

- `observeItems()` **only** streams local Room L2 → L1 cache emissions and never performs network I/O.
- `refresh()` fetches the latest page from `RemoteDataSource` and upserts it into Room, which automatically invalidates the Room `Flow`, updates the L1 mirror, and pushes fresh items to the ViewModel.

Without calling `RefreshFooItemsUseCase()`, a fresh install with an empty database would stay empty indefinitely instead of following the cold-start read + background reconciliation path in [HappyPath1_ColdStartRead.md](../../arch-mobile-system-design/assets/HappyPath1_ColdStartRead.md).

---

## 2. Canonical Pattern

```kotlin
private var initialRefresh = true

val uiState: StateFlow<FooListUiState> = observeFooItems()
    .map { result ->
        when (result) {
            is Result.Success -> FooListUiState.Success(result.data)
            is Result.Error -> FooListUiState.Error(result.error.toStringRes())
        }
    }
    .onStart {
        if (initialRefresh) {
            initialRefresh = false
            viewModelScope.launch { refreshFooItems() }
        }
    }
    .stateIn(
        scope = viewModelScope,
        started = SharingStarted.WhileSubscribed(5_000),
        initialValue = FooListUiState.Loading,
    )
```

---

## 3. Why `.onStart` Beats `init {}` and Composable `LaunchedEffect`

| Approach | Execution Timing | Cold-Start Cache Speed | Testability & UDF Alignment |
| :--- | :--- | :--- | :--- |
| **`.onStart` + `viewModelScope.launch` + `initialRefresh` (Recommended)** | Lazy on first UI subscription | Immediate (`<100ms` Room/L1 emit) | High: ViewModel construction has no side effects; UI stays pure |
| **Direct `suspend refresh()` inside `.onStart` (Anti-Pattern)** | Lazy on first UI subscription | **Blocked** until HTTP call finishes | Breaks offline-first instant cache render |
| **`ViewModel.init { viewModelScope.launch { refresh() } }`** | Eager at construction time | Immediate | Lower: fires network work even if `uiState` is never collected, complicating unit tests |
| **Composable `LaunchedEffect(Unit) { vm.refresh() }`** | On every composition entry / rotation | Immediate | Poor: leaks data-loading orchestration into the UI and re-triggers on config changes |

---

## 4. Two Critical Rules

### Rule 1: Always Launch Asynchronously Inside `.onStart`
`Flow.onStart { ... }` executes sequentially **before** upstream collection starts. Calling a `suspend` function directly inside `.onStart` suspends collection of `observeFooItems()` until the network call finishes:

```kotlin
// Avoid: blocks cached Room/L1 items from emitting until network returns
.onStart {
    refreshFooItems()
}

// Prefer: non-blocking concurrent refresh while Room/L1 emits immediately
.onStart {
    if (initialRefresh) {
        initialRefresh = false
        viewModelScope.launch { refreshFooItems() }
    }
}
```

### Rule 2: Guard Against `WhileSubscribed(5_000)` Restarts (Unless Intentional)
When the app stays in the background for more than 5 seconds and returns to the foreground, `SharingStarted.WhileSubscribed(5_000)` cancels and later restarts the upstream flow, invoking `.onStart` again:

- **One-shot initial fetch (default):** Keep `private var initialRefresh = true` so the refresh runs once per ViewModel lifetime.
- **Refresh on >5s resume (opt-in):** Omit the guard only when you explicitly want stale-while-revalidate refetching whenever the user returns after >5 seconds in the background (ideally backed by a repository freshness TTL).

---

## 5. Surfacing Initial Refresh Errors (Return Zero Pattern)

When you also want to surface initial refresh failures to the user without wiping cached items, combine `observeFooItems()` with a private `_userMessage = MutableStateFlow<UserMessage?>(null)` (see [snackbar_user_message_pattern.md](snackbar_user_message_pattern.md), [FooListViewModelTemplate.md](../assets/FooListViewModelTemplate.md), and [FooDetailViewModelTemplate.md](../assets/FooDetailViewModelTemplate.md)):

- If `refreshFooItems()` returns `Result.Error` while cached items exist → keep `Success(items, snackbarMessage)` visible and show a non-blocking Snackbar.
- If `refreshFooItems()` returns `Result.Error` while the cache is empty → show full-screen `Error(messageRes)`.
- Clear the consumed message by ID via `onSnackbarMessageShown(messageId)` using `_userMessage.update { ... }`.

---

## References
- [ViewModel Reference Documentation](documentation.md)
- [State Combining Patterns & Gotchas](state_combining_patterns.md)
- [Return Zero UserMessage Pattern](snackbar_user_message_pattern.md)
- [FooListViewModelTemplate_MVVM.md](../../arch-mobile-client-unidirectional-data-flow/assets/FooListViewModelTemplate_MVVM.md)
- [FooListViewModelTemplate.md](../assets/FooListViewModelTemplate.md)
- [FooListPullToRefreshViewModelTemplate.md](../assets/FooListPullToRefreshViewModelTemplate.md)
- [FooDetailViewModelTemplate.md](../assets/FooDetailViewModelTemplate.md)
- [FooDetailViewModelTemplate_Pattern2.md](../assets/FooDetailViewModelTemplate_Pattern2.md)
- [HappyPath1_ColdStartRead.md](../../arch-mobile-system-design/assets/HappyPath1_ColdStartRead.md)
- [OfflineFirstFooItemsRepositoryTemplate.md](../../data-repository/assets/OfflineFirstFooItemsRepositoryTemplate.md)
