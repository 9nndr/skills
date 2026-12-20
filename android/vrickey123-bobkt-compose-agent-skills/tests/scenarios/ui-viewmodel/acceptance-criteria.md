# UI ViewModel Acceptance Criteria

**Domain**: `ui-viewmodel`
**Purpose**: Skill testing acceptance criteria for validating generated ViewModel code with Unidirectional Data Flow (UDF) and coroutines.

---

## 1. Correct Import Patterns

### 1.1 ViewModel & Coroutine Flow Imports
#### ✅ CORRECT: Lifecycle & Coroutine Imports
```kotlin
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import javax.inject.Inject
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.launch
```

### 1.2 Anti-Patterns (ERRORS)
#### ❌ INCORRECT: Forbidden Imports & Deprecated Types
```kotlin
// WRONG - Leaking Android Context into ViewModel causes memory leaks
import android.content.Context
import android.app.Activity

// WRONG - Using GlobalScope bypasses ViewModel lifecycle cancellation
import kotlinx.coroutines.GlobalScope

// WRONG - Using LiveData in pure Kotlin Coroutine Flow architecture
import androidx.lifecycle.LiveData
import androidx.lifecycle.MutableLiveData
```

---

## 2. Construction & Initialization Patterns

### 2.1 ✅ CORRECT: Hilt Injection & State Initalization
```kotlin
@HiltViewModel
class FooDetailViewModel @Inject constructor(
    private val getFooDetailUseCase: GetFooDetailUseCase,
    private val dispatchers: CoroutineDispatchers,
) : ViewModel()
```

### 2.2 ❌ INCORRECT: Missing Annotation or Public Mutable State
```kotlin
// WRONG - Missing @HiltViewModel or exposing mutable state directly
class FooDetailViewModel(val repo: FooRepository) : ViewModel() {
    val uiState = MutableStateFlow<UiState>(UiState.Loading)
}
```

---

## 3. Code Generation & Idiomatic Usage Patterns

### 3.1 ✅ CORRECT: WhileSubscribed Debounce Pattern
```kotlin
val uiState: StateFlow<FooDetailUiState> = getFooDetailUseCase(id)
    .map { FooDetailUiState.Success(it) }
    .stateIn(
        scope = viewModelScope,
        started = SharingStarted.WhileSubscribed(5_000),
        initialValue = FooDetailUiState.Loading,
    )
```

### 3.2 ❌ INCORRECT: Hardcoded Dispatcher or Eager Subscription
```kotlin
// WRONG - SharingStarted.Eagerly wastes network/battery resources when UI is in background
val uiState = flow.stateIn(viewModelScope, SharingStarted.Eagerly, initial)
```
