# HTTP Status to DataError Mapping Matrix

According to Return Zero Deep Dive 04 ("Errors are normal, not exceptional"), errors are partitioned strictly by architectural layer and mapped to typed `DataError.Network` variants inside `Result<D, DataError.Network>`.

| HTTP Code | Classification | Responsible Layer | Action / Strategy | DataError Mapping | UI Presentation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **400 Bad Request** | Permanent Client Error | Repository | Never retry; fail immediately | `DataError.Network.BAD_INPUT` | Inline validation via `toStringRes()` |
| **401 Unauthorized** | Session Error | Network / Auth / Repo | Refresh token or trigger re-auth | `DataError.Network.UNAUTHORIZED` | Redirect to login / invalid credentials |
| **403 Forbidden** | Permanent Client Error | Repository | Never retry; access denied | `DataError.Network.FORBIDDEN` | Permission denied via `toStringRes()` |
| **404 Not Found** | Permanent Client Error | Repository | Never retry; resource missing | `DataError.Network.NOT_FOUND` | Dedicated empty/missing state |
| **408 Request Timeout** | Timeout | Network / Repository | Map after retry budget exhausted | `DataError.Network.REQUEST_TIMEOUT` | Retry banner / `toStringRes()` |
| **429 Too Many Requests** | Rate Limit | OkHttp / Repository | Respect `Retry-After` or back off | `DataError.Network.TOO_MANY_REQUESTS` | Non-blocking rate-limit notice |
| **500..599 Server Error** | Transient Server Error | OkHttp Interceptor | Exponential backoff + jitter (up to 3x) | `DataError.Network.SERVER_ERROR` (if retries fail) | Retry snackbar / non-blocking toast |
| **Serialization Failure** | Payload Mismatch | Repository (`safeNetworkCall`) | Catch `SerializationException` | `DataError.Network.SERIALIZATION` | Fallback error via `toStringRes()` |
| **Network Loss / Socket** | Connectivity Outage | `NetworkObserver` / Repo | Persistent banner; `NO_INTERNET` on call | `DataError.Network.NO_INTERNET` | Top-level non-blocking Offline Banner |

## Architectural Rules
1. **Never Retry 4xx Errors**: 4xx errors represent permanent client defects (invalid input, forbidden action, missing resource). Retrying wastes radio power and battery without changing the outcome.
2. **Exponential Backoff with Random Jitter**:
   $$\text{backoff} = \min(\text{maxBackoff}, \text{base} \times 2^{\text{attempt}}) + \text{Random}(0, \text{jitter})$$
   Jitter prevents the "thundering herd" problem when the backend recovers.
3. **Idempotency Check Before Retry**:
   Only retry HTTP methods that are inherently safe (`GET`, `HEAD`, `PUT`, `DELETE`) or `POST` requests bearing an `Idempotency-Key` header (client-generated UUID from Outbox).
