---
name: arch-mobile-client-unidirectional-data-flow
description: Enforce Unidirectional Data Flow (UDF) across Android client presentation, domain, and data layers ("Events flow up, state flows down").
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-09-15'
  keywords:
  - UDF
  - Unidirectional Data Flow
  - UiState
  - StateFlow
  - State Hoisting
---

# Architecture: Mobile Client Unidirectional Data Flow (UDF)

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| UDF Cycle | Deterministic loop: User events flow up to ViewModel; immutable UiState flows down to UI. |
| `StateFlow<UiState>` | Hot state holder emitting single-source truth to Compose tree. |
| Event Hoisting | Exposing pure lambdas (`(String) -> Unit`) from visual screens to stateful routes. |
| Recomposition Isolation | Passing targeted immutable models to prevent cascade recompositions. |

## UDF Architecture Cycle

```mermaid
graph TD
    User([User Gesture / Tap]) -->|Triggers Lambda| Screen[Stateless Composable Screen]
    Screen -->|Event Hoisting| Route[Stateful Route Composable]
    Route -->|ViewModel Intent| VM[ViewModel]
    VM -->|invoke| UseCase[Domain UseCase]
    UseCase -->|performAction / refresh| Repo[FooItemsRepository]
    Repo -->|Atomic Write| Room[(Room SQLite)]
    Room -->|Cold Flow Invalidation| Repo
    Repo -->|Hot Mirror Update| StateFlow[L1 StateFlow]
    StateFlow -->|stateIn 5000ms| VM
    VM -->|Immutable UiState| Route
    Route -->|Recomposes Only Changed Rows| Screen
```

## Core Rules & Guardrails
1. **Events Flow Up, State Flows Down**: Composables never mutate state; they fire hoisted callbacks.
2. **UI as Pure Function**: Given `UiState`, screen rendering is completely deterministic.
3. **Hot StateFlow in ViewModel**: Convert cold flows using `stateIn(WhileSubscribed(5_000))`.
4. **Zero ViewModel in Screen**: Stateless screens accept only plain data and callbacks, enabling `@Preview`.
5. **Lazy Non-Blocking Initial Refresh**: Trigger one-shot `RefreshFooItemsUseCase()` inside `.onStart` via `viewModelScope.launch` with an `initialRefresh` guard so cached Room/L1 items render immediately.

## References
- [UDF Reference Documentation](references/documentation.md)
- [Return Zero Deep Dive 01: Layer Enforcement](https://returnzero.dev/study/mobile/design/android-app-template#dd1)

## Trigger Phrases
- "Unidirectional Data Flow", "UDF Compose", "events up state down"
- "UiState StateFlow", "state hoisting Compose", "recomposition isolation"
