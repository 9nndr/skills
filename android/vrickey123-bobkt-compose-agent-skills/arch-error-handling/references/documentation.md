# Architecture: Error Handling

Error handling models failures as typed `RootError` hierarchies wrapped in a custom `Result<D, E : RootError>` rather than unhandled runtime exceptions or `kotlin.Result`. The network, repository, and UI layers each own a distinct tier so raw HTTP codes and I/O failures map cleanly into `DataError` and localized `@StringRes` UI states (see [Return Zero Error Handling](https://returnzero.dev/study/mobile/design/android-app-template#dd4)).

---

## Component Overview

| Attribute | Specification |
| :--- | :--- |
| **Layer & Scope** | Cross-Cutting Architecture (`:core:network`, `:core:utils`, `:core:ui`, Domain) |
| **Primary API** | `RetryInterceptor`, `safeNetworkCall`, `RootError`, `DataError`, `Result`, `toStringRes()` |
| **Key Collaborators** | `OkHttpClient`, Repositories, ViewModels, `OfflineBanner` |

---

## Public API

| Function / Component | Parameters | Return Type | Concurrency / Dispatcher | Description |
| :--- | :--- | :--- | :--- | :--- |
| `RetryInterceptor` | `chain: Interceptor.Chain` | `Response` | OkHttp ThreadPool | Automatically retries transient 5xx/timeout failures with exponential backoff & jitter. |
| `safeNetworkCall()` | `execute: suspend () -> Response<T>` | `Result<T, DataError.Network>` | `suspend` | Maps network/serialization exceptions and HTTP codes into typed `DataError.Network` (rethrowing `CancellationException`). |
| `NetworkObserver.isOnline` | None | `Flow<Boolean>` | Cold `Flow` | Emits real-time device connectivity status (`true` = online, `false` = offline). |

---

## Data Models & Schema

### HTTP Status to DataError Mapping (`Error Matrix`)
*Deterministic ownership and retry policy matrix.*

| HTTP Status | Category | Layer Responsibility | Retry Policy | Domain Mapping | UI Presentation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **5xx / Timeout** | Transient Infrastructure | OkHttp Network Layer | Exponential backoff (3 attempts with jitter) | `DataError.Network.SERVER_ERROR` / `REQUEST_TIMEOUT` (if retries fail) | Non-blocking error via `toStringRes()`; keep cached data |
| **400 Bad Request** | Permanent Client Error | Repository Layer | Never Retry (0 attempts) | `DataError.Network.BAD_INPUT` | Inline field error via `toStringRes()` |
| **401 Unauthorized** | Session Error | Network / Repository | Token refresh or fail fast | `DataError.Network.UNAUTHORIZED` | Redirect to login / invalid credentials message |
| **403 Forbidden** | Permanent Auth Error | Repository Layer | Never Retry (0 attempts) | `DataError.Network.FORBIDDEN` | Permission gate / `toStringRes()` |
| **404 Not Found** | Permanent Resource Error | Repository Layer | Never Retry (0 attempts) | `DataError.Network.NOT_FOUND` | Full-screen `ErrorState` / empty state |
| **Network Loss** | Session Connectivity | UI Tier (`NetworkObserver`) | Handled via WorkManager | `DataError.Network.NO_INTERNET` on active request | Persistent, non-blocking `OfflineBanner` |

---

## Code Example

```kotlin
suspend fun login(email: String, password: String): Result<User, DataError.Network> {
    return when (val result = safeNetworkCall { api.login(LoginRequest(email, password)) }) {
        is Result.Success -> Result.Success(result.data.toDomainUser())
        is Result.Error -> Result.Error(result.error)
    }
}
```

---

## Architectural Rules & Guardrails

### 1. Three-Tiered Error Partitioning
1. **Network Layer (OkHttp)**: Owns transient transport failures (`SocketTimeoutException`, 502 Bad Gateway). Retries silently with exponential backoff.
2. **Repository Layer**: Owns semantic error translation via `safeNetworkCall` / `safeRemoteCall`, returning `Result<D, DataError.Network>` (or `Result<Unit, DataError.Network>` per Option 1).
3. **UI Layer**: Owns presentation state and localized rendering via `DataError.Network.toStringRes()` and `NetworkObserver`.

### 2. Never Retry 4xx Errors
A 4xx HTTP response signals an invalid request, missing resource, or authentication violation. Retrying a 4xx error wastes cellular radio power and battery.

### 3. Only Retry Idempotent Methods
`RetryInterceptor` must only retry idempotent HTTP verbs (`GET`, `PUT`, `DELETE`) or `POST` requests bearing a client-minted `Idempotency-Key` header.

### 4. Non-Blocking Session Feedback
Network outages must not trigger modal error dialogs. Surface a persistent `OfflineBanner` while continuing to display cached SQLite data.

---

## Anti-Patterns & Pitfalls

| Anti-Pattern | Why It Fails | Canonical Remediation |
| :--- | :--- | :--- |
| **Retrying 4xx HTTP Errors** | Permanent errors cannot succeed on retry; wastes battery and bandwidth. | Map 4xx immediately to `DataError.Network` without retry. |
| **Using `kotlin.Result` / `runCatching`** | Traps `CancellationException` and loses compile-time error types. | Return custom `Result<D, E : RootError>` and rethrow `CancellationException`. |
| **Leaking Retrofit Exceptions to UI** | Couples Compose composables to network wire transport. | Wrap calls in `safeNetworkCall` and expose typed `DataError`s. |

---

## Implementation Patterns & Templates
- [ErrorFlowSequenceDiagram.md](../assets/ErrorFlowSequenceDiagram.md)
- [HttpStatusToDomainErrorMatrix.md](../assets/HttpStatusToDomainErrorMatrix.md)
- [SafeNetworkCallTemplate.md](../../core-network/assets/SafeNetworkCallTemplate.md)
- [DataErrorToStringResTemplate.md](../../core-ui/assets/DataErrorToStringResTemplate.md)

---

## References
- [documentation.md](../../core-network/references/documentation.md)
- [documentation.md](../../core-utils/references/documentation.md)
- [error_modeling.md](../../data-repository/references/error_modeling.md)
- [snackbar_user_message_pattern.md](../../ui-viewmodel/references/snackbar_user_message_pattern.md)
