# Unidirectional Data Flow Acceptance Criteria

**Domain**: `arch-mobile-client-unidirectional-data-flow`
**Purpose**: Skill testing acceptance criteria for Intent/State/Effect unidirectional architecture.

---

## 1. Correct Import Patterns

### 1.1 State & Event Declarations
#### ✅ CORRECT: Immutable State Hierarchy
```kotlin
package com.example.fooapp.feature.udf

import kotlinx.coroutines.flow.SharedFlow
import kotlinx.coroutines.flow.StateFlow
```

### 1.2 Anti-Patterns (ERRORS)
#### ❌ INCORRECT: Two-Way Data Binding
```kotlin
// WRONG - Two-way data binding violates unidirectional state flow
import androidx.databinding.ObservableField
```

---

## 2. Construction & Initialization Patterns

### 2.1 ✅ CORRECT: Sealed UDF Triad
```kotlin
sealed interface FooUiState {
    data object Loading : FooUiState
    data class Content(val title: String) : FooUiState
    data class Error(val message: String) : FooUiState
}

sealed interface FooUiEvent {
    data object Refresh : FooUiEvent
    data class ItemClicked(val id: String) : FooUiEvent
}

sealed interface FooUiEffect {
    data class NavigateToDetail(val id: String) : FooUiEffect
    data class ShowSnackbar(val message: String) : FooUiEffect
}
```

### 2.2 ❌ INCORRECT: Mutable State Leaks
```kotlin
// WRONG - Exposing mutable state variables directly
var title: String = ""
```

---

## 3. Code Generation & Idiomatic Usage Patterns

### 3.1 ✅ CORRECT: Single Event Dispatcher Method
```kotlin
fun onEvent(event: FooUiEvent) {
    when (event) {
        is FooUiEvent.Refresh -> refreshData()
        is FooUiEvent.ItemClicked -> emitEffect(FooUiEffect.NavigateToDetail(event.id))
    }
}
```

### 3.2 ❌ INCORRECT: Multiple Ad-Hoc ViewModel Setters
```kotlin
// WRONG - Ad-hoc mutation methods instead of event dispatch
fun setTitle(title: String)
fun setError(error: String)
```
