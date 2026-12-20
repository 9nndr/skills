# Core Utilities (Core / Domain)

The `core-utils` module provides fundamental typed domain error primitives (`RootError`, `DataError`, `AuthError`) and a custom sealed `Result<D, E>` wrapper used across application layers. In the Return Zero architecture, it enforces compile-time exhaustive error handling without throwing raw exceptions or leaking `Throwable`.

---

## Component Overview

| Attribute | Specification |
| :--- | :--- |
| **Layer & Scope** | Core Utilities (`:core:utils`) |
| **Primary API** | `RootError`, `DataError`, `AuthError`, `Result<D, E>` |
| **Key Collaborators** | Repositories, ViewModels, UseCases |

---

## Public API

| Type | Variant / Properties | Supertype | Description |
| :--- | :--- | :--- | :--- |
| `RootError` | None | `sealed interface` | Root marker interface for all domain error trees. |
| `DataError.Network` | `NO_INTERNET`, `REQUEST_TIMEOUT`, `UNAUTHORIZED`, `FORBIDDEN`, `NOT_FOUND`, `TOO_MANY_REQUESTS`, `SERVER_ERROR`, `SERIALIZATION`, `BAD_INPUT`, `UNKNOWN` | `DataError : RootError` | Typed network errors mapped from HTTP codes and I/O exceptions. |
| `DataError.Local` | `DISK_FULL`, `NOT_FOUND`, `CORRUPTED` | `DataError : RootError` | Typed local storage errors emitted by Room observation flows. |
| `AuthError` | `Registration.EMAIL_TAKEN`, `Registration.PASSWORD_TOO_WEAK` | `RootError` | Modular domain error tree extending `RootError`. |
| `Result<out D, out E : RootError>` | `Success(data: D)`, `Error(error: E)` | `sealed interface` | Custom typed result wrapper replacing `kotlin.Result`. |

---

## Code Example

```kotlin
sealed interface RootError

sealed interface DataError : RootError {
    enum class Network : DataError {
        NO_INTERNET, REQUEST_TIMEOUT, UNAUTHORIZED, FORBIDDEN,
        NOT_FOUND, TOO_MANY_REQUESTS, SERVER_ERROR, SERIALIZATION, BAD_INPUT, UNKNOWN
    }
    enum class Local : DataError { DISK_FULL, NOT_FOUND, CORRUPTED }
}

sealed interface Result<out D, out E : RootError> {
    data class Success<out D>(val data: D) : Result<D, Nothing>
    data class Error<out E : RootError>(val error: E) : Result<Nothing, E>
}
```

---

## Architectural Rules & Guardrails

### 1. Zero Android Platform Dependencies
`core-utils` must remain pure JVM Kotlin. Domain error types and `Result` must not import Android SDK classes (`android.*`), maintaining fast unit testability and cross-module portability.

### 2. Avoid `kotlin.Result<T>` at Repository Boundaries
`kotlin.Result<T>` hardcodes failures to `Throwable` and traps `CancellationException` inside `runCatching`. Always use the custom `Result<D, E : RootError>` sealed interface.

### 3. Model Domain Failures Exhaustively
Never expose raw HTTP status codes (e.g. 404, 403) or Retrofit `HttpException` to UseCases or ViewModels. Repositories must map infrastructure exceptions into typed `DataError` values before returning or emitting.

---

## Anti-Patterns & Pitfalls

| Anti-Pattern | Why It Fails | Canonical Remediation |
| :--- | :--- | :--- |
| **Leaking HTTP Exceptions to UI** | Propagating `IOException` or `HttpException` couples UI layers to network transport details. | Map exceptions to `DataError` via `safeNetworkCall` in Repository. |
| **Using `kotlin.Result` / `runCatching`** | `runCatching` catches `CancellationException` and loses compile-time error types. | Return custom `Result<D, E : RootError>` and rethrow `CancellationException`. |
| **Swallowing Errors with `println(e)`** | Hides failures from callers and stalls UI loading spinners indefinitely. | Explicitly return or emit `Result.Error(...)`. |

## Implementation Patterns & Templates
- [RootErrorTemplate.md](../assets/RootErrorTemplate.md)
- [DataErrorTemplate.md](../assets/DataErrorTemplate.md)
- [ResultTemplate.md](../assets/ResultTemplate.md)

## References
- [error_modeling.md](../../data-repository/references/error_modeling.md)
- [documentation.md](../../core-network/references/documentation.md)

## Documentation Web Links
- https://returnzero.dev/study/mobile/design/android-app-template#dd4

## Dependencies
- `org.jetbrains.kotlinx:kotlinx-coroutines-core`
