# Error Handling Pattern (Production-Grade)

Two-layer parse-then-map. Battle-tested for Firebase + Ktor + local DB.

**Layers:**
1. `Result<R, E : Error>` — outcome
2. `Error` interface — user-facing message + optional debug info
3. `ParsedError` — `{code, rawMessage, cause}`
4. `ErrorParser` — one global: `Throwable → ParsedError`
5. `<Domain>ErrorMapper` — one per feature: `(ParsedError, <Domain>Operation) → user message`

## Root types

**`shared/src/commonMain/kotlin/<pkg>/core/Result.kt`**
```kotlin
sealed interface Result<out R, out E> {
    data class Success<R>(val data: R?) : Result<R, Nothing>
    data class Failure<E : Error>(val error: E?) : Result<Nothing, E>
}
```

**`shared/src/commonMain/kotlin/<pkg>/core/Error.kt`**
```kotlin
interface Error {
    val message: String
    val debugInfo: DebugErrorInfo? get() = null
}

data class DebugErrorInfo(
    val code: String? = null,
    val rawMessage: String? = null,
    val stackTrace: String? = null,
    val extra: Map<String, String> = emptyMap(),
)
```

## Global parser

**`shared/src/commonMain/kotlin/<pkg>/data/remote/error/ParsedError.kt`**
```kotlin
data class ParsedError(
    val code: String?,
    val rawMessage: String?,
    val cause: Throwable?,
)
```

**`shared/src/commonMain/kotlin/<pkg>/data/remote/error/ErrorParser.kt`**
```kotlin
object ErrorParser {
    fun parse(t: Throwable): ParsedError = when (t) {
        is FirebaseFunctionsException -> ParsedError(t.code.name, t.message, t)
        is FirebaseAuthException -> ParsedError(extractAuthCode(t.message), t.message, t)
        is FirebaseFirestoreException -> ParsedError(null, t.message, t)
        is ClientRequestException -> ParsedError("HTTP_${t.response.status.value}", t.message, t)
        is HttpRequestTimeoutException -> ParsedError("TIMEOUT", t.message, t)
        else -> ParsedError(null, t.message, t)
    }

    private fun extractAuthCode(msg: String?): String? {
        if (msg.isNullOrEmpty()) return null
        return Regex("""\[auth/([^\]]+)\]""").find(msg)?.groupValues?.getOrNull(1)
    }
}
```

## Per-domain mapper

**`shared/src/commonMain/kotlin/<pkg>/utils/errorMappers/<Domain>ErrorMapper.kt`**
```kotlin
// Must cover every operation the feature's data sources reference — the CRUD
// templates use FETCH, GET_BY_ID, UPSERT, DELETE; add domain-specific ops on top.
enum class BookingOperation {
    FETCH, GET_BY_ID, UPSERT, DELETE, APPROVE, REJECT, CANCEL,
    START_RENTAL, VERIFY_CODE, END_RENTAL, GENERIC,
}

object BookingErrorMapper {
    fun toUserMessage(
        parsed: ParsedError,
        operation: BookingOperation = BookingOperation.GENERIC,
    ): String {
        val code = parsed.code?.uppercase()?.replace("-", "_") ?: ""
        val raw = parsed.rawMessage?.uppercase() ?: ""
        val combined = "$code $raw"

        return when {
            "BOOKING_NOT_FOUND" in combined -> "This booking could not be found."
            "NOT_A_PARTICIPANT" in combined -> "You don't have permission for this booking."
            "ALREADY_APPROVED" in combined -> "This booking has already been approved."
            "ALREADY_CANCELED" in combined -> "This booking has already been canceled."
            "VERIFICATION_EXPIRED" in combined -> "The verification code has expired."
            "INVALID_CODE" in combined -> "The code you entered is incorrect."
            "UNAVAILABLE" in combined -> "Check your network connection and try again."
            "PERMISSION_DENIED" in combined -> "You don't have permission for this action."
            "TIMEOUT" in combined -> "Request timed out. Try again."
            else -> when (operation) {
                BookingOperation.FETCH -> "Unable to load bookings. Try again."
                BookingOperation.APPROVE -> "Failed to approve booking. Try again."
                BookingOperation.REJECT -> "Failed to reject booking. Try again."
                BookingOperation.CANCEL -> "Failed to cancel booking. Try again."
                BookingOperation.VERIFY_CODE -> "Failed to verify code. Try again."
                BookingOperation.START_RENTAL -> "Failed to start rental. Try again."
                BookingOperation.END_RENTAL -> "Failed to end rental. Try again."
                BookingOperation.UPSERT -> "Failed to save booking. Try again."
                BookingOperation.DELETE -> "Failed to delete booking. Try again."
                BookingOperation.GET_BY_ID -> "Could not load this booking. Try again."
                BookingOperation.GENERIC -> "Something went wrong. Try again."
            }
        }
    }
}
```

Create one `<Domain>ErrorMapper` per feature. Each has its own `<Domain>Operation` enum.

## Concrete domain Error class

**`shared/src/commonMain/kotlin/<pkg>/domain/model/<feat>/<Feature>Error.kt`**
```kotlin
data class BookingError(
    override val message: String,
    override val debugInfo: DebugErrorInfo? = null,
) : Error

fun bookingError(parsed: ParsedError, op: BookingOperation) = BookingError(
    message = BookingErrorMapper.toUserMessage(parsed, op),
    debugInfo = DebugErrorInfo(
        code = parsed.code,
        rawMessage = parsed.rawMessage,
        stackTrace = parsed.cause?.stackTraceToString(),
    ),
)
```

## Usage in RemoteDataSource (where the pipeline runs for remote calls)

Remote data source suspend methods **never throw across the boundary** (except rethrowing `CancellationException`). Each one catches, parses, maps, and returns `Result` — see `templates/remote-datasource.kt.md`:

```kotlin
class BookingRemoteDataSourceService(/* ... */) : BookingRemoteDataSource {

    private fun toBookingError(e: Throwable, operation: BookingOperation): BookingError {
        val parsed = ErrorParser.parse(e)
        platformLogger("BookingRemote", "${operation.name} failed: code=${parsed.code}")
        return bookingError(parsed, operation)
    }

    override suspend fun approve(bookingId: String): Result<Unit, Error> = try {
        functions.httpsCallable("approveBooking").invoke(mapOf("bookingId" to bookingId))
        Result.Success(Unit)
    } catch (e: CancellationException) { throw e }
    catch (e: Throwable) { Result.Failure(toBookingError(e, BookingOperation.APPROVE)) }
}
```

## Usage in Repository

The repository consumes `Result` from the remote data source as-is, and applies the **same** pipeline to local DB throwables:

```kotlin
// Remote call: already a Result — just forward (or map data).
override suspend fun approve(bookingId: String): Result<Unit, Error> =
    remote.approve(bookingId)

// Local DB flow: repository owns the catch → parse → map.
override fun observeAll(): Flow<Result<List<Booking>, Error>> =
    local.observeByOwner(uid)
        .map<List<Booking>, Result<List<Booking>, Error>> { Result.Success(it) }
        .catch { emit(Result.Failure(bookingError(ErrorParser.parse(it), BookingOperation.FETCH))) }
```

## Usage in ViewModel

```kotlin
scope.launch {
    when (val r = useCases.approve(bookingId)) {
        is Result.Success -> _events.send("Approved")
        is Result.Failure -> {
            _events.send(r.error?.message ?: "Unknown")
            r.error?.debugInfo?.let { platformLogger("approve failed", it.toString()) }
        }
    }
}
```

## Rules

1. **Never throw across data → domain.** Remote data source methods catch → `ErrorParser.parse` → `<Domain>ErrorMapper` → `Result.Failure`. Repository applies the same pipeline to local DB throwables. Nothing above the data layer ever sees a raw `Throwable.message`.
2. **Always re-throw `CancellationException`.**
3. **`ErrorParser` global.** Extend `when` when new SDK exception types appear.
4. **One `Mapper` per feature.** In `utils/errorMappers/`.
5. **`<Domain>Operation` enum** — enumerate every operation for operation-aware fallbacks.
6. **Business codes matched in `combined` string** — backend/Firebase Functions return codes like `BOOKING_NOT_FOUND`.
7. **`DebugErrorInfo` for logging only.** Never render to UI. Ship to Crashlytics/Sentry.
8. **`message` field is UI-ready.** For i18n later, replace with resource keys at presentation layer.