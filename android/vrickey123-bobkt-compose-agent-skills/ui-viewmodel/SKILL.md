---
name: ui-viewmodel
description: Build Jetpack ViewModels exposing hot StateFlow<UiState> with 5,000ms WhileSubscribed debounce timeouts, NetworkObserver, and SavedStateHandle argument extraction.
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-09-15'
  keywords:
  - ViewModel
  - StateFlow
  - WhileSubscribed
  - SavedStateHandle
  - HiltViewModel
---

# Presentation: UI ViewModels & Reactive State

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| `@HiltViewModel` | Lifecycle-retained state holder decoupling UI composables from business interactors. |
| `StateFlow<UiState>` | Single hot observable stream emitting immutable LCE states to the UI. |
| `WhileSubscribed(5_000)` | 5-second debounce timeout preventing flow restarts during screen rotation. |
| `SavedStateHandle` | Bundle container restoring navigation arguments across system process death. |
| `NetworkObserver` | Reactive connectivity stream merged with data to toggle offline banners non-blockingly. |

## Core Rules & Guardrails
1. **5,000ms Subscription Timeout**: Always convert flows using `stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), ...)`.
2. **Single Immutable UiState**: Expose exactly one `StateFlow<UiState>` per screen surface.
3. **Non-Blocking Offline State**: Expose a pure `isOffline: StateFlow<Boolean>` from `NetworkObserver` for persistent `OfflineBanner` display and merge it with repository streams so cached data remains visible (reserve `UserMessage` snackbars for transient action/refresh errors).
4. **Thin Event Handlers**: Validate parameters and delegate directly to UseCases/Repositories; avoid fat logic.
5. **Pattern 1 Default**: Default to `FooDetailViewModelTemplate.md`; use `Pattern 2` only when explicitly requested.
6. **Complete UiState Test Coverage**: All ViewModel test suites (`*ViewModelTest.kt`) MUST contain test cases covering every sealed `UiState` variant (`Loading`, `Success`, `Error`).
7. **Lazy Non-Blocking Initial Refresh**: Trigger one-shot `Refresh*UseCase()` via `viewModelScope.launch` inside `.onStart` with an `initialRefresh` guard so cached Room/L1 items render immediately.

## Code Templates & Assets
- [FooListViewModelTemplate.md](assets/FooListViewModelTemplate.md): Non-PTR MVVM list ViewModel (`Loading`, `Success`, `Error`) combining `observeFooItems()` with Return Zero `UserMessage` snackbar state, guarded `.onStart` refresh, and `stateIn(5_000)`.
- [FooListPullToRefreshViewModelTemplate.md](assets/FooListPullToRefreshViewModelTemplate.md): Stale-while-revalidate pull-to-refresh ViewModel (`Live`, `Cached`, `Offline`, `Empty`) exposing pure `isOffline` for `OfflineBanner` and bundling `LocalState` + short-duration `UserMessage` snackbars with `stateIn(5_000)`.
- [FooDetailViewModelTemplate.md](assets/FooDetailViewModelTemplate.md): Pattern 1 shared-model detail ViewModel with guarded `.onStart` refresh and `UserMessage` snackbar state.
- [FooDetailViewModelTemplate_Pattern2.md](assets/FooDetailViewModelTemplate_Pattern2.md): Pattern 2 dedicated full-content detail ViewModel with guarded `.onStart` refresh and `UserMessage` snackbar state.
- [LoginViewModelTemplate.md](assets/LoginViewModelTemplate.md): Transactional ViewModel mapping `Result.Error` via `DataError.Network.toStringRes()`.

## References
- [ViewModel Reference Documentation](references/documentation.md)
- [State Combining Patterns & Gotchas](references/state_combining_patterns.md)
- [Why Call Refresh in Flow.onStart](references/WhyCallRefreshInFlowOnStart.md)
- [Return Zero Snackbar UserMessage Pattern](references/snackbar_user_message_pattern.md)
- [Google Architecture Guide: UI Layer State Production](https://developer.android.com/topic/architecture/ui-layer/state-production)

## Trigger Phrases
- "FooListViewModel", "FooDetailViewModel", "WhileSubscribed(5_000)"
- "StateFlow UiState", "SavedStateHandle toRoute", "HiltViewModel"
- "NetworkObserver offline", "stateIn debounce"
