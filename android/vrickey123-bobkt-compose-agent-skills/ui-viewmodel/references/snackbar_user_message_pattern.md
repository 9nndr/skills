# Return Zero `UserMessage` Pattern (Events as State for Snackbars)

Following **Return Zero**'s State Management and Error Handling guidelines (*"Errors are normal, not exceptional"*), **short-duration transient** user-facing feedback—such as failed optimistic actions (`onLike`) or failed background/pull-to-refresh requests—is modeled as an **ID-tagged `UserMessage` field inside `UiState`** with an explicit consumed-once callback (`onSnackbarMessageShown(messageId)`), rather than a fire-and-forget `SharedFlow` or raw `@StringRes Int?`. Persistent environmental status such as device connectivity loss (`isOffline`) should be rendered with a declarative `OfflineBanner` instead of a `UserMessage` snackbar.

---

## 1. Core Principles

1. **Non-Blocking Error Presentation:** A failed action or background refresh must **never** wipe out already-loaded content with a full-screen error screen. Keep cached items visible in `Success(items, snackbarMessage)` (or `Live` / `Cached` / `Offline` in stale-while-revalidate) and surface the error as a non-blocking Snackbar. Reserve full-screen `Error(messageRes)` for failed initial loads when there is no cached data to render.
2. **Events as State:** Embed transient messages inside `StateFlow<UiState>` so they remain part of the single immutable state snapshot, survive configuration changes (rotation), and stay easy to render in `@Preview` and assert in tests.
3. **Unique Message Identity + Consumed-Once Ack:** Tag each message with a unique `id: Long` so `StateFlow` never deduplicates back-to-back identical errors and the ViewModel only clears the exact message the UI finished displaying.
4. **Transient Snackbars vs. Persistent `OfflineBanner`:** Reserve `UserMessage` snackbars strictly for short-duration one-shot feedback (failed refresh, failed mutation). Model persistent connectivity loss via a pure `isOffline: StateFlow<Boolean>` driving a declarative `OfflineBanner` (Return Zero DD4) so `isOffline` stays side-effect-free and Compose `LaunchedEffect` never has to manage indefinite snackbar durations.

---

## 2. Why Alternatives Fail

| Approach | Survives Rotation | Handles Identical Consecutive Errors | Race-Free Clear | Verdict |
| :--- | :---: | :---: | :---: | :--- |
| **`UserMessage(id, messageResId)` in `UiState` + `onSnackbarMessageShown(id)`** | Yes | Yes (unique `id`) | Yes (ID-checked `.update`) | **Recommended** |
| **Raw `@StringRes Int?` / `String?` in `UiState` + blind `null`** | Yes | **No** (`StateFlow` conflates equal values) | **No** (blind `null` can wipe a newer error) | Avoid for snackbars |
| **`SharedFlow(replay = 0)`** | **No** (dropped while `STOPPED`) | Yes | N/A | Avoid (dropped events) |
| **`Channel` + `receiveAsFlow()`** | Buffered, outside `UiState` | Yes | Single-consumer only | Breaks pure `UiState` snapshot & previews |

---

## 3. Canonical End-to-End Implementation

### Step 1: Define `UserMessage` and Embed It in `UiState`

```kotlin
data class UserMessage(
    val id: Long = UUID.randomUUID().mostSignificantBits,
    @StringRes val messageResId: Int,
)

sealed interface FooListUiState {
    data object Loading : FooListUiState
    data class Success(
        val items: List<FooItem>,
        val snackbarMessage: UserMessage? = null,
    ) : FooListUiState
    data class Error(@StringRes val messageRes: Int) : FooListUiState
}
```

> **Multi-module tip:** Each feature template declares `UserMessage` inline so templates remain self-contained. In a multi-module project with multiple features (e.g., `:feature:foo-list` and `:feature:foo-detail`), lift `UserMessage` into `:core:ui` so all screens share one definition.

### Step 2: Combine `_userMessage` in the ViewModel and Clear by ID

```kotlin
private val _userMessage = MutableStateFlow<UserMessage?>(null)

val uiState: StateFlow<FooListUiState> = combine(
    observeFooItems(),
    _userMessage,
) { result, userMessage ->
    when (result) {
        is Result.Success -> {
            if (result.data.isEmpty() && userMessage != null) {
                FooListUiState.Error(userMessage.messageResId)
            } else {
                FooListUiState.Success(
                    items = result.data,
                    snackbarMessage = userMessage,
                )
            }
        }
        is Result.Error -> FooListUiState.Error(
            userMessage?.messageResId ?: result.error.toStringRes()
        )
    }
}.stateIn(
    scope = viewModelScope,
    started = SharingStarted.WhileSubscribed(5_000),
    initialValue = FooListUiState.Loading,
)

fun onLike(itemId: String) {
    viewModelScope.launch {
        when (val result = performFooAction(itemId, FooActionKind.LIKE)) {
            is Result.Success -> Unit
            is Result.Error -> _userMessage.value = UserMessage(
                messageResId = result.error.toStringRes()
            )
        }
    }
}

fun onSnackbarMessageShown(messageId: Long) {
    _userMessage.update { current -> if (current?.id == messageId) null else current }
}
```

Why `_userMessage.update { current -> if (current?.id == messageId) null else current }` matters: if Error B arrives just as Error A's snackbar finishes dismissing, Error A's `onSnackbarMessageShown(errorA.id)` sees `current?.id != errorA.id` and preserves Error B instead of silently wiping it out.

### Step 3: Consume in Compose with `LaunchedEffect(snackbarMessage?.id)`

```kotlin
val snackbarMessage = (uiState as? FooListUiState.Success)?.snackbarMessage
val messageText = snackbarMessage?.let { stringResource(it.messageResId) }

LaunchedEffect(snackbarMessage?.id) {
    if (snackbarMessage != null && messageText != null) {
        snackbarHostState.showSnackbar(messageText)
        onSnackbarMessageShown(snackbarMessage.id)
    }
}
```

- Keying `LaunchedEffect` on `snackbarMessage?.id` guarantees that a second identical error (same `messageResId`, new `id`) re-triggers the snackbar, while unrelated recompositions do not.
- Calling `onSnackbarMessageShown(snackbarMessage.id)` **after** `showSnackbar(...)` returns guarantees the message is not replayed on subsequent rotations.
- Never declare a nested `Scaffold` in feature screens—either hoist `snackbarHostState` from the root `AppNav` scaffold or overlay `SnackbarHost` inside the screen's root `Box` as shown in [FooListScreenStaleWhileRevalidateTemplate.md](../../ui-screen/assets/FooListScreenStaleWhileRevalidateTemplate.md).

---

## 4. Testing Checklist (Layer 2 & Layer 4)

Follow [ViewModelCoroutinesTestStaleWhileRevalidateTemplate.md](../../arch-testing-strategies/assets/ViewModelCoroutinesTestStaleWhileRevalidateTemplate.md) and [ComposeUiTestStaleWhileRevalidateTemplate.md](../../arch-testing-strategies/assets/ComposeUiTestStaleWhileRevalidateTemplate.md) to verify all four behaviors:

1. **Non-blocking failure:** When cached items exist and `refresh` or `onLike` returns `Result.Error`, `uiState` remains `Success` with cached items intact and `snackbarMessage?.messageResId` equals the mapped `@StringRes`.
2. **Consumed-once clear:** Calling `onSnackbarMessageShown(message.id)` transitions `snackbarMessage` back to `null`.
3. **Race protection:** Calling `onSnackbarMessageShown(oldId)` after a newer `UserMessage` is emitted does **not** clear the newer message.
4. **Consecutive identical errors:** Triggering the same `DataError` twice emits two `UserMessage` instances with distinct `id` values.

---

## 5. References

### Repo Documentation & Templates
- [ViewModel Reference Documentation](documentation.md)
- [State Combining Patterns & Gotchas](state_combining_patterns.md)
- [Why Call Refresh in Flow.onStart](WhyCallRefreshInFlowOnStart.md)
- [Error Handling Reference Documentation](../../arch-error-handling/references/documentation.md)
- [FooListViewModelTemplate.md](../assets/FooListViewModelTemplate.md)
- [FooListPullToRefreshViewModelTemplate.md](../assets/FooListPullToRefreshViewModelTemplate.md)
- [FooDetailViewModelTemplate.md](../assets/FooDetailViewModelTemplate.md)
- [FooDetailViewModelTemplate_Pattern2.md](../assets/FooDetailViewModelTemplate_Pattern2.md)
- [FooListScreenStaleWhileRevalidateTemplate.md](../../ui-screen/assets/FooListScreenStaleWhileRevalidateTemplate.md)
- [ViewModelCoroutinesTestStaleWhileRevalidateTemplate.md](../../arch-testing-strategies/assets/ViewModelCoroutinesTestStaleWhileRevalidateTemplate.md)
- [ComposeUiTestStaleWhileRevalidateTemplate.md](../../arch-testing-strategies/assets/ComposeUiTestStaleWhileRevalidateTemplate.md)

### External Documentation
- https://returnzero.dev/study/mobile/concepts/state-management
- https://returnzero.dev/study/mobile/design/android-app-template#dd4
- https://developer.android.com/topic/architecture/ui-layer/events#consuming-trigger-updates-state
