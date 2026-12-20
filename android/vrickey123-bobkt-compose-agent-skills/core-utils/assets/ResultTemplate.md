```kotlin
package com.example.fooapp.core.utils

/**
 * Custom Result wrapper enforcing strongly-typed domain errors.
 * Replaces kotlin.Result to guarantee callers handle specific error variants
 * at compile time via exhaustive `when` blocks instead of generic Throwables.
 *
 * Option 1 Convention: For side-effecting operations without a return payload
 * (e.g., `refresh()` or `performAction()`), use `Result<Unit, DataError.Network>`
 * directly rather than defining an `EmptyResult` typealias.
 */
sealed interface Result<out D, out E : RootError> {
    data class Success<out D>(val data: D) : Result<D, Nothing>
    data class Error<out E : RootError>(val error: E) : Result<Nothing, E>
}
```
