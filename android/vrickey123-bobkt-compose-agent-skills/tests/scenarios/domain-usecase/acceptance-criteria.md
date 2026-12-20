# Domain UseCase Acceptance Criteria

**Domain**: `domain-usecase`
**Purpose**: Skill testing acceptance criteria for validating pure JVM/Kotlin domain use cases.

---

## 1. Correct Import Patterns

### 1.1 Pure Kotlin & Inversion Imports
#### ✅ CORRECT: Dependency Injection & Flow
```kotlin
import javax.inject.Inject
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map
```

### 1.2 Anti-Patterns (ERRORS)
#### ❌ INCORRECT: Android Framework Leaks (Zero Tolerance)
```kotlin
// WRONG - Domain module must remain pure Kotlin JVM with ZERO Android dependencies
import android.content.Context
import android.os.Bundle
import androidx.lifecycle.ViewModel
import androidx.compose.runtime.Composable
```

---

## 2. Construction & Initialization Patterns

### 2.1 ✅ CORRECT: Injectable Class
```kotlin
class GetFooDetailUseCase @Inject constructor(
    private val repository: FooDetailRepository,
)
```

### 2.2 ❌ INCORRECT: Concrete Implementation Leaks
```kotlin
// WRONG - Depending on concrete Room DAO or Retrofit client directly
class GetFooDetailUseCase(
    private val dao: FooDetailEntityDao,
    private val api: FooDetailApi,
)
```

---

## 3. Code Generation & Idiomatic Usage Patterns

### 3.1 ✅ CORRECT: Operator Fun Invoke
```kotlin
operator fun invoke(itemId: String): Flow<FooDetail> {
    return repository.observeDetail(itemId)
}
```

### 3.2 ❌ INCORRECT: Non-Idiomatic Method Names
```kotlin
// WRONG - UseCases should be callable like functions via invoke()
fun execute(itemId: String): Flow<FooDetail>
```
