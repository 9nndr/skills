# Networking

How the app talks to an HTTP API: one client, typed results, the local database as the source of truth, and tests
against a fake server.

## Choose one stack

| Stack | Pick it when |
| --- | --- |
| Retrofit + OkHttp + kotlinx.serialization | Android-only app, REST API, you want interfaces with annotations |
| Ktor client (OkHttp engine) + kotlinx.serialization | Code may move to Kotlin Multiplatform, or you prefer plain functions |

Both are fine; mixing them is not. Use kotlinx.serialization rather than Gson or Moshi-reflect: it is generated at
compile time, so R8 cannot strip the fields it needs, and it fails loudly on missing fields.

```kotlin
// Retrofit with kotlinx.serialization: add com.squareup.retrofit2:converter-kotlinx-serialization
// (same version as Retrofit) and the org.jetbrains.kotlin.plugin.serialization Gradle plugin.
val json = Json { ignoreUnknownKeys = true; explicitNulls = false }

val retrofit = Retrofit.Builder()
    .baseUrl(BuildConfig.API_BASE_URL)                 // must end with "/"
    .client(okHttp)
    .addConverterFactory(json.asConverterFactory("application/json".toMediaType()))
    .build()

interface Api {
    @GET("items") suspend fun items(@Query("since") since: Long?): List<ItemDto>
    @POST("items") suspend fun create(@Body item: NewItemDto): ItemDto
}
```

- `ignoreUnknownKeys = true`: the server can add fields without breaking installed apps that cannot be updated.
- DTOs (`@Serializable data class ItemDto`) stay in `data/`; map them to domain models at the Repository boundary.
  The UI never sees a DTO.

## One OkHttp client per process

Create it once in the container (`architecture-and-data.md`). Each client has its own connection pool and thread
pool; one per request leaks threads and loses connection reuse.

```kotlin
val okHttp = OkHttpClient.Builder()
    .connectTimeout(10, TimeUnit.SECONDS)
    .readTimeout(20, TimeUnit.SECONDS)
    .callTimeout(30, TimeUnit.SECONDS)                // upper bound for the whole call, retries included
    .addInterceptor(AuthInterceptor(tokens))
    .apply {
        if (BuildConfig.DEBUG) addInterceptor(HttpLoggingInterceptor().setLevel(HttpLoggingInterceptor.Level.BASIC))
    }
    .build()
```

- **Never log bodies or headers in release builds.** They contain tokens and personal data, and logcat is readable by
  anyone with adb. `BODY` level only in debug, and redact `Authorization` (`redactHeader("Authorization")`).
- Long LLM or upload calls need a longer `readTimeout` on a separate client built with `okHttp.newBuilder()`, which
  shares the pool.

## Authentication

- An `Interceptor` adds `Authorization: Bearer <token>` from an in-memory cache. Do not read a token from disk or call
  a suspend function per request inside the interceptor.
- An `Authenticator` handles `401`: refresh the token once (synchronized, so ten parallel calls cause one refresh),
  retry, and return `null` if the refresh fails so the call ends instead of looping.
- With Firebase Auth, `user.getIdToken(false)` returns a cached token and refreshes it when it is close to expiry.

## Errors as values

Convert network failures at the Repository so ViewModels handle a small closed set, not exceptions:

```kotlin
sealed interface NetResult<out T> {
    data class Ok<T>(val value: T) : NetResult<T>
    data object Offline : NetResult<Nothing>                 // IOException: no network, timeout, DNS
    data class Http(val code: Int) : NetResult<Nothing>      // 4xx / 5xx
    data object Unauthorized : NetResult<Nothing>            // 401 after the refresh failed: sign the user out
}

suspend fun <T> call(block: suspend () -> T): NetResult<T> = try {
    NetResult.Ok(block())
} catch (e: CancellationException) {
    throw e                                                  // never swallow cancellation
} catch (e: HttpException) {
    if (e.code() == 401) NetResult.Unauthorized else NetResult.Http(e.code())
} catch (e: IOException) {
    NetResult.Offline
}
```

- Rethrow `CancellationException`. Catching it (for example with `catch (e: Exception)`) keeps a cancelled screen's
  coroutine running.
- A `SerializationException` is a bug (the server and app disagree), not a network error: let it reach crash
  reporting instead of showing "no connection".
- Show the user what they can do: "You're offline, changes will sync later" beats a status code.

## Offline first

- The UI reads from Room (`Flow`), never directly from the network. A refresh writes into Room and the screen
  updates by itself. This also gives you instant start-up and a working app on a plane.
- Writes go to Room first with a "not synced" mark, then upload. Upload pending rows with WorkManager and a
  `NetworkType.CONNECTED` constraint so they survive process death (`notifications-and-alarms.md`).
- Retry automatically only what is safe to repeat: `GET`, and writes made idempotent with a client-generated id
  (UUID) that the server deduplicates. A blind retry of `POST /payments` can charge twice.
- Back off between retries (WorkManager's exponential backoff, or 1 s, 2 s, 4 s with jitter) and stop after a few
  tries.
- Do not check connectivity before each call to decide whether to try; the check can be wrong both ways. Make the
  call and handle `Offline`. Observe connectivity only to show a banner or to trigger a sync when it comes back.

## Security

- HTTPS only. `android:usesCleartextTraffic="false"` is the default from API 28; keep it. For a local dev server over
  HTTP, allow only that host in a debug-only `network_security_config.xml` (in `src/debug/res/xml/`).
- Base URLs per build type in `buildConfigField`, so a debug build can never write to production data by accident.
- No API key for a paid service in the app (Hard rule 5): call your own backend, which holds the key
  (`auth-sync-and-backend.md`).
- Certificate pinning breaks the app when the server's certificate rotates and cannot be fixed without an update.
  Use it only with a backup pin and a rotation plan.

## Images

Use Coil (`coil-compose` with its OkHttp network module) and pass it the same OkHttp client so it shares the pool and
the interceptors. Set a size on `AsyncImage` so it does not decode full-resolution images into small thumbnails.

## Testing

- Unit-test the Repository against `MockWebServer` (OkHttp's `mockwebserver3`): enqueue responses, including `500`,
  a slow response (a body delay longer than the read timeout) and malformed JSON, and assert the `NetResult` and what was written to Room.
- Assert the request too (`takeRequest()`): path, query, headers, body. This catches a missing auth header or a wrong
  date format.
- On an emulator, test with the network off (`adb -s <serial> shell svc wifi disable` and `svc data disable`, then
  `enable`), and on a slow network (Extended controls, Cellular, Network type). Only on an emulator: these commands
  change real settings on a phone.
