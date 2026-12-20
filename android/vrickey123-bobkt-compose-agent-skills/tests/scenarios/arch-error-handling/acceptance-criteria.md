# Arch Error Handling Acceptance Criteria

**Domain**: `arch-error-handling`
**Purpose**: Skill testing acceptance criteria for typed error boundaries (`RootError`, `DataError`, `Result`), `safeNetworkCall`, and graceful degradation.

---

## 1. Correct Import Patterns

### 1.1 Result & Error Hierarchy Imports
#### ✅ CORRECT: Typed Error & Coroutine Cancellation Imports
```kotlin
package com.example.fooapp.core.network.util

import com.example.fooapp.core.utils.DataError
import com.example.fooapp.core.utils.Result
import kotlinx.coroutines.CancellationException
```

### 1.2 Anti-Patterns (ERRORS)
#### ❌ INCORRECT: Catching and Swallowing CancellationException
```kotlin
// WRONG - Catching general Exception without rethrowing CancellationException breaks coroutines
catch (e: Exception) {
    // silently swallowed
}
```

---

## 2. Construction & Initialization Patterns

### 2.1 ✅ CORRECT: Sealed Result & RootError Hierarchy
```kotlin
sealed interface RootError

sealed interface Result<out D, out E : RootError> {
    data class Success<out D>(val data: D) : Result<D, Nothing>
    data class Error<out E : RootError>(val error: E) : Result<Nothing, E>
}
```

### 2.2 ❌ INCORRECT: Raw Unchecked Exceptions Leaked Across Layers
```kotlin
// WRONG - Throwing raw RuntimeException across layer boundaries
fun execute(): T = throw RuntimeException("Network down")
```

---

## 3. Code Generation & Idiomatic Usage Patterns

### 3.1 ✅ CORRECT: `safeNetworkCall` with Cancellation Rethrow
```kotlin
suspend inline fun <T> safeNetworkCall(
    crossinline execute: suspend () -> retrofit2.Response<T>
): Result<T, DataError.Network> {
    val response = try {
        execute()
    } catch (e: CancellationException) {
        throw e
    } catch (e: Exception) {
        return Result.Error(DataError.Network.UNKNOWN)
    }
    return if (response.isSuccessful) {
        val body = response.body()
        if (body != null) Result.Success(body) else Result.Error(DataError.Network.UNKNOWN)
    } else {
        Result.Error(DataError.Network.SERVER_ERROR)
    }
}
```

### 3.2 ❌ INCORRECT: Empty Catch Block
```kotlin
// WRONG - Swallowing errors silently
try {
    block()
} catch (e: Exception) {
}
```
