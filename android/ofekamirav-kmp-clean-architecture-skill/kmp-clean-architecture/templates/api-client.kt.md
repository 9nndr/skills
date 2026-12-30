# External API Client Template

Two variants for calling third-party APIs from the shared module. Pick by one question: **does the API need a secret key?**

> The worked example below uses a weather/forecast provider — a **placeholder domain**, chosen only because it demonstrates merging two independent endpoints in parallel. Substitute your own provider and domain types (`Forecast` → whatever your app fetches); the structure, error mapping, and secret-key rules are what the template teaches.

> **The rule:** third-party API keys NEVER ship in the client binary. Any API that authenticates with a secret key is called from Cloud Functions (variant B), with the key in Secret Manager (`defineSecret`). BuildKonfig is for **non-secret** config only (cloud names, publishable keys, upload presets, feature flags) — anything in BuildKonfig can be extracted from the APK/IPA.

## Variant A — Direct Ktor client (public / no-secret APIs)

**Location:** `shared/src/commonMain/kotlin/<pkg>/data/remote/api/<Provider>Api.kt`

For open APIs (public data, no key, or a key that is explicitly publishable). `HttpClient` comes from Koin (`createHttpClient` in `templates/koin-module.kt.md` — ContentNegotiation + Logging + HttpTimeout already installed).

```kotlin
class OpenWeatherApi(
    private val client: HttpClient,
) {
    private fun toForecastError(t: Throwable, op: ForecastOperation): ForecastError {
        val parsed = ErrorParser.parse(t)   // handles ResponseException -> "HTTP_404" etc.
        return ForecastError(
            message = ForecastErrorMapper.toUserMessage(parsed, op),
            debugInfo = DebugErrorInfo(code = parsed.code, rawMessage = parsed.rawMessage),
        )
    }

    suspend fun getForecast(lat: Double, lng: Double): Result<Forecast, ForecastError> = try {
        val dto: ForecastResponseDto = client.get("https://api.example.com/v1/forecast") {
            parameter("lat", lat)
            parameter("lng", lng)
        }.body()
        Result.Success(dto.toDomain())
    } catch (e: CancellationException) { throw e }
    catch (t: Throwable) {
        Result.Failure(toForecastError(t, ForecastOperation.GET_FORECAST))
    }
}
```

```kotlin
@Serializable
data class ForecastResponseDto(
    val hours: List<HourDto> = emptyList(),
) { fun toDomain(): Forecast = /* map */ }
```

- DTOs in `data/remote/dto/<provider>/`, `@Serializable`, defaults on optional fields, `toDomain()` mappers alongside.
- `ErrorParser` already maps `ClientRequestException` → `HTTP_<status>` and `HttpRequestTimeoutException` → `TIMEOUT` (see `templates/error-handling.kt.md`); extend the provider's `<Domain>ErrorMapper` for API-specific status codes.
- Non-secret config (base URL override, publishable key) may come from `BuildKonfig.<FIELD>`.

## Variant B — Functions-proxy client (secret-key APIs)

**Location:** same `data/remote/api/` package — but the class takes `FirebaseFunctions`, **not** `HttpClient`. The Ktor call to the third party happens server-side (see `templates/backend/firebase-functions.md`); the secret lives in `defineSecret("<PROVIDER>_API_KEY")`.

```kotlin
class WeatherProviderApi(
    private val functions: FirebaseFunctions,
) {
    private fun toForecastError(t: Throwable, op: ForecastOperation): ForecastError { /* as above */ }

    suspend fun getForecast(lat: Double, lng: Double, days: Int = 7): Result<WeeklyForecast, ForecastError> = try {
        // Independent endpoints -> parallel callables
        val (weather, tides) = coroutineScope {
            val w = async { getWeatherPoint(lat, lng, days) }
            val t = async { getTideExtremes(lat, lng, days) }
            w.await() to t.await()
        }
        if (weather is Result.Failure) return Result.Failure(weather.error)
        if (tides is Result.Failure) return Result.Failure(tides.error)

        val merged = mergeToWeekly(
            (weather as Result.Success).data ?: return Result.Failure(ForecastError("Weather is null")),
            (tides as Result.Success).data ?: return Result.Failure(ForecastError("Tides are null")),
        )
        Result.Success(merged)
    } catch (e: CancellationException) { throw e }
    catch (t: Throwable) {
        Result.Failure(toForecastError(t, ForecastOperation.GET_FORECAST))
    }

    private suspend fun getWeatherPoint(lat: Double, lng: Double, days: Int): Result<WeatherResponseDto, ForecastError> = try {
        val result = functions.httpsCallable("getWeatherPoint")
            .invoke(mapOf("lat" to lat, "lng" to lng, "days" to days))
        Result.Success(result.data<WeatherResponseDto>())
    } catch (e: CancellationException) { throw e }
    catch (t: Throwable) { Result.Failure(toForecastError(t, ForecastOperation.GET_FORECAST)) }

    private suspend fun getTideExtremes(lat: Double, lng: Double, days: Int): Result<TidesResponseDto, ForecastError> = try {
        val result = functions.httpsCallable("getTideExtremes")
            .invoke(mapOf("lat" to lat, "lng" to lng, "days" to days))
        Result.Success(result.data<TidesResponseDto>())
    } catch (e: CancellationException) { throw e }
    catch (t: Throwable) { Result.Failure(toForecastError(t, ForecastOperation.GET_FORECAST)) }
}
```

Server side, each callable is a thin proxy: validate input → call the third party with `<PROVIDER>_API_KEY.value()` in the header → return the JSON body as-is (the client's DTO mirrors the provider's response shape). Track quota usage in a Firestore doc if the provider bills per request.

## Choosing a variant

| Signal | Variant |
| --- | --- |
| API key marked "secret" / billed per key / can mutate data | **B — Functions proxy** |
| Publishable key or no key at all | A — Direct Ktor |
| Response needs server-side enrichment (RAG, scoring, caching across users) | B |
| Latency-critical + fully public | A |

Both variants are DI'd identically (`single { <Provider>Api(get()) }`) and consumed by repositories the same way — repositories never know which transport is behind the API class.
