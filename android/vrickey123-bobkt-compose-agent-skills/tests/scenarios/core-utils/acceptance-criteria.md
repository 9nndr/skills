# Core Utils Acceptance Criteria

**Domain**: `core-utils`
**Purpose**: Skill testing acceptance criteria for CoroutineDispatchers abstractions and utility extensions.

---

## 1. Correct Import Patterns

### 1.1 Dispatchers & Time Imports
#### ✅ CORRECT: Dispatcher Declarations
```kotlin
import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.Dispatchers
```

### 1.2 Anti-Patterns (ERRORS)
#### ❌ INCORRECT: Deprecated Date APIs
```kotlin
// WRONG - Legacy java.util.Date
import java.util.Date
import java.text.SimpleDateFormat
```

---

## 2. Construction & Initialization Patterns

### 2.1 ✅ CORRECT: Injectable Dispatchers Interface
```kotlin
interface CoroutineDispatchers {
    val io: CoroutineDispatcher
    val computation: CoroutineDispatcher
    val main: CoroutineDispatcher
}
```

### 2.2 ❌ INCORRECT: Static Hardcoded Dispatchers
```kotlin
// WRONG - Direct Dispatchers.IO in production classes prevents deterministic testing
Dispatchers.IO
```

---

## 3. Code Generation & Idiomatic Usage Patterns

### 3.1 ✅ CORRECT: Default Implementation
```kotlin
class DefaultCoroutineDispatchers : CoroutineDispatchers {
    override val io: CoroutineDispatcher = Dispatchers.IO
    override val computation: CoroutineDispatcher = Dispatchers.Default
    override val main: CoroutineDispatcher = Dispatchers.Main
}
```

### 3.2 ❌ INCORRECT: Thread Manipulation
```kotlin
// WRONG - Creating raw threads
Thread {}.start()
```
