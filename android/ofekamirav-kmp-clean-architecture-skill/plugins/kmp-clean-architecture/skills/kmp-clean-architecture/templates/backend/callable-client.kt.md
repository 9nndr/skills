# Callable Client Template (KMP side)

How the shared module calls Firebase Cloud Functions callables. Pairs with `templates/backend/firebase-functions.md` (server) and `templates/error-handling.kt.md` (Result/ErrorParser).

**Location:** `shared/src/commonMain/kotlin/<pkg>/data/remote/datasource/<feature>/<Entity>RemoteDataSourceService.kt`

## Pattern

`FirebaseFunctions` (gitlive) is injected via Koin (`single<FirebaseFunctions> { Firebase.functions }`). Every call site is:

1. Build a `@Serializable` request payload (or a plain `mapOf` for trivial payloads).
2. `functions.httpsCallable("<name>").invoke(payload)`.
3. Decode with `result.data<Dto>()` — never `Map`.
4. `try/catch` → `ErrorParser.parse` → `<Domain>ErrorMapper` → `Result.Failure(domainError)`.

```kotlin
class BookingRemoteDataSourceService(
    private val functions: FirebaseFunctions,
) : BookingRemoteDataSource {

    private fun toBookingError(t: Throwable, op: BookingOperation): BookingError {
        val parsed = ErrorParser.parse(t)
        platformLogger("BookingRemote", "${op.name} failed: code=${parsed.code} msg=${parsed.rawMessage}")
        return BookingError(
            message = BookingErrorMapper.toUserMessage(parsed, op),
            debugInfo = DebugErrorInfo(code = parsed.code, rawMessage = parsed.rawMessage),
        )
    }

    // ---- Fire-and-forget style callable (server does all logic) ----
    override suspend fun approve(bookingId: String): Result<Unit, BookingError> = try {
        val payload = mapOf("bookingId" to bookingId)
        functions.httpsCallable("approveBooking").invoke(payload)
        Result.Success(Unit)
    } catch (e: CancellationException) { throw e }
    catch (t: Throwable) {
        Result.Failure(toBookingError(t, BookingOperation.APPROVE))
    }

    // ---- Callable returning a DTO ----
    override suspend fun initiateRental(bookingId: String): Result<InitiateRentalResponse, BookingError> = try {
        val payload = InitiateRentalRequest(bookingId = bookingId)   // @Serializable
        val result = functions.httpsCallable("startRentalInitiate").invoke(payload)
        val dto: InitiateRentalResponseDto = result.data()
        Result.Success(dto.toDomain())
    } catch (e: CancellationException) { throw e }
    catch (t: Throwable) {
        Result.Failure(toBookingError(t, BookingOperation.START_RENTAL))
    }
}
```

## DTOs

```kotlin
@Serializable
data class InitiateRentalRequest(val bookingId: String)

@Serializable
data class InitiateRentalResponseDto(
    val displayCode: String? = null,        // default every nullable — server may omit fields
    val verificationInfo: VerificationInfoDto,
) { fun toDomain(): InitiateRentalResponse = /* map */ }
```

- Request and response DTOs live in `data/remote/dto/<feature>/`. Field names must match the TS callable's zod schema / return shape exactly (use `@SerialName` when they diverge).
- Give every optional field a default so a server rollout that adds/omits fields never crashes old clients.

## Error contract with the server

The server's `withCallable` throws `HttpsError(code, "BUSINESS_CODE")`. On the client this surfaces as `FirebaseFunctionsException`; `ErrorParser` extracts both:

```kotlin
is FirebaseFunctionsException -> ParsedError(t.code.name, t.message, t)
// parsed.code       -> "NOT_FOUND", "FAILED_PRECONDITION", "RESOURCE_EXHAUSTED", "INTERNAL"...
// parsed.rawMessage -> "BOOKING_NOT_FOUND", "ALREADY_APPROVED", "RATE_LIMIT_APPROVEBOOKING"...
```

The `<Domain>ErrorMapper` matches business codes in `"$code $rawMessage"` (see `error-handling.kt.md`). This is why the server puts stable business codes in the message: gRPC codes alone are too coarse for good UX copy.

## Rules

1. **One RemoteDataSourceService per feature**; repository composes it with the local DAO.
2. **Always decode via `result.data<Dto>()`** with kotlinx-serialization DTOs — never parse maps by hand.
3. **Always re-throw `CancellationException`.**
4. **Never leak `FirebaseFunctionsException`** above the data layer — everything returns domain `Result`.
5. **Callable names are string constants shared with the backend** — a typo compiles fine and fails at runtime; keep the names in one `object CallableNames` if the surface grows.
6. Independent callables can run in parallel with `coroutineScope { async { ... } }` — see the Functions-proxy variant in `templates/api-client.kt.md`.
