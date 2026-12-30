# Google Places Template (autocomplete + place details)

Address/venue search in KMP shared code. Pairs with `templates/backend/firebase-functions.md` (server) and `templates/backend/callable-client.kt.md` (client pattern).

> **The rule (Core Rule 12):** the Places API key NEVER ships in the client — it is a billed secret. Do NOT use the platform Places SDKs (Android `com.google.android.libraries.places`, iOS `GooglePlaces`) — both require embedding the key in the binary. Proxy through Firebase Callables instead; the key lives in Secret Manager (`defineSecret("PLACES_API_KEY")`). This is the same decision as `templates/api-client.kt.md` Variant B.

Because the transport is a callable, the whole integration is **pure commonMain — no expect/actual needed**. The only platform-specific piece is an optional device-location provider for location bias (see `reference/module-structure.md`, `LocationProvider` expect/actual):

```kotlin
// Only if you bias results by device location:
expect class LocationProvider {
    suspend fun lastKnown(): LatLng?      // null when permission denied / unavailable
}
```

## Domain models

**`shared/src/commonMain/kotlin/<pkg>/domain/model/places/Place.kt`**
```kotlin
data class PlaceSuggestion(
    val placeId: String,
    val primaryText: String,      // "Cafe Rimon"
    val secondaryText: String,    // "Ben Yehuda St 12, Jerusalem"
)

data class PlaceDetails(
    val placeId: String,
    val name: String,
    val address: String,
    val lat: Double,
    val lng: Double,
)

data class LatLng(val lat: Double, val lng: Double)
```

**`shared/src/commonMain/kotlin/<pkg>/domain/model/places/PlacesError.kt`** — implements `Error`, same shape as every `<Feature>Error` (`templates/error-handling.kt.md`).

## Error mapper

**`shared/src/commonMain/kotlin/<pkg>/utils/errorMappers/PlacesErrorMapper.kt`**
```kotlin
enum class PlacesOperation { AUTOCOMPLETE, PLACE_DETAILS, GENERIC }

object PlacesErrorMapper {
    fun toUserMessage(parsed: ParsedError, operation: PlacesOperation = PlacesOperation.GENERIC): String {
        val combined = "${parsed.code?.uppercase()?.replace("-", "_") ?: ""} ${parsed.rawMessage?.uppercase() ?: ""}"
        return when {
            "RESOURCE_EXHAUSTED" in combined -> "Too many searches. Try again in a moment."
            "UNAVAILABLE" in combined -> "Check your network connection and try again."
            "TIMEOUT" in combined -> "Request timed out. Try again."
            else -> when (operation) {
                PlacesOperation.AUTOCOMPLETE -> "Address search failed. Try again."
                PlacesOperation.PLACE_DETAILS -> "Could not load this place. Try again."
                PlacesOperation.GENERIC -> "Something went wrong. Try again."
            }
        }
    }
}
```

## DTOs (client — mirror the callable's return shape)

**`shared/src/commonMain/kotlin/<pkg>/data/remote/dto/places/PlaceDtos.kt`**
```kotlin
@Serializable
data class AutocompleteRequest(
    val query: String,
    val sessionToken: String,           // one token per search session — see Billing note
    val lat: Double? = null,            // optional location bias
    val lng: Double? = null,
)

@Serializable
data class PlaceSuggestionDto(
    val placeId: String = "",
    val primaryText: String = "",
    val secondaryText: String = "",
)

@Serializable
data class AutocompleteResponseDto(val suggestions: List<PlaceSuggestionDto> = emptyList())

@Serializable
data class PlaceDetailsRequest(val placeId: String, val sessionToken: String)

@Serializable
data class PlaceDetailsDto(
    val placeId: String = "",
    val name: String = "",
    val address: String = "",
    val lat: Double = 0.0,
    val lng: Double = 0.0,
)
```

**DTO ↔ domain via extension functions** (Core Rule 9), alongside the DTOs:
```kotlin
fun PlaceSuggestionDto.toDomain(): PlaceSuggestion =
    PlaceSuggestion(placeId = placeId, primaryText = primaryText, secondaryText = secondaryText)

fun PlaceDetailsDto.toDomain(): PlaceDetails =
    PlaceDetails(placeId = placeId, name = name, address = address, lat = lat, lng = lng)
```

## RemoteDataSource (commonMain, callable client)

**`shared/src/commonMain/kotlin/<pkg>/data/remote/datasource/places/PlacesRemoteDataSource.kt`**
```kotlin
interface PlacesRemoteDataSource {
    suspend fun autocomplete(query: String, sessionToken: String, bias: LatLng? = null): Result<List<PlaceSuggestion>, Error>
    suspend fun placeDetails(placeId: String, sessionToken: String): Result<PlaceDetails, Error>
}

class PlacesRemoteDataSourceService(
    private val functions: FirebaseFunctions,
) : PlacesRemoteDataSource {

    private fun toPlacesError(t: Throwable, op: PlacesOperation): PlacesError {
        val parsed = ErrorParser.parse(t)
        platformLogger("PlacesRemote", "${op.name} failed: code=${parsed.code}")
        return PlacesError(
            message = PlacesErrorMapper.toUserMessage(parsed, op),
            debugInfo = DebugErrorInfo(code = parsed.code, rawMessage = parsed.rawMessage),
        )
    }

    override suspend fun autocomplete(query: String, sessionToken: String, bias: LatLng?): Result<List<PlaceSuggestion>, Error> = try {
        val result = functions.httpsCallable("placesAutocomplete")
            .invoke(AutocompleteRequest(query = query, sessionToken = sessionToken, lat = bias?.lat, lng = bias?.lng))
        val dto: AutocompleteResponseDto = result.data()
        Result.Success(dto.suggestions.map { it.toDomain() })
    } catch (e: CancellationException) { throw e }
    catch (t: Throwable) { Result.Failure(toPlacesError(t, PlacesOperation.AUTOCOMPLETE)) }

    override suspend fun placeDetails(placeId: String, sessionToken: String): Result<PlaceDetails, Error> = try {
        val result = functions.httpsCallable("placeDetails")
            .invoke(PlaceDetailsRequest(placeId = placeId, sessionToken = sessionToken))
        val dto: PlaceDetailsDto = result.data()
        Result.Success(dto.toDomain())
    } catch (e: CancellationException) { throw e }
    catch (t: Throwable) { Result.Failure(toPlacesError(t, PlacesOperation.PLACE_DETAILS)) }
}
```

## Server side (Functions, TypeScript — Places API (New) REST)

Thin proxy per `templates/backend/firebase-functions.md` (`withCallable` + zod + rate limit). The key stays server-side in the `X-Goog-Api-Key` header:

```ts
const PLACES_API_KEY = defineSecret("PLACES_API_KEY");

export const placesAutocomplete = withCallable(
  { secrets: [PLACES_API_KEY], schema: autocompleteSchema, rateLimit: { perMinute: 30 } },
  async ({ query, sessionToken, lat, lng }) => {
    const res = await fetch("https://places.googleapis.com/v1/places:autocomplete", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": PLACES_API_KEY.value(),
      },
      body: JSON.stringify({
        input: query,
        sessionToken,
        ...(lat != null && lng != null
          ? { locationBias: { circle: { center: { latitude: lat, longitude: lng }, radius: 20000 } } }
          : {}),
      }),
    });
    if (!res.ok) throw new HttpsError("internal", "PLACES_UPSTREAM_ERROR");
    const body = await res.json();
    // Re-shape to the client DTO — never return the raw provider payload.
    return {
      suggestions: (body.suggestions ?? []).map((s: any) => ({
        placeId: s.placePrediction?.placeId ?? "",
        primaryText: s.placePrediction?.structuredFormat?.mainText?.text ?? "",
        secondaryText: s.placePrediction?.structuredFormat?.secondaryText?.text ?? "",
      })),
    };
  },
);

export const placeDetails = withCallable(
  { secrets: [PLACES_API_KEY], schema: placeDetailsSchema, rateLimit: { perMinute: 30 } },
  async ({ placeId, sessionToken }) => {
    const res = await fetch(
      `https://places.googleapis.com/v1/places/${encodeURIComponent(placeId)}?sessionToken=${encodeURIComponent(sessionToken)}`,
      {
        headers: {
          "X-Goog-Api-Key": PLACES_API_KEY.value(),
          "X-Goog-FieldMask": "id,displayName,formattedAddress,location",
        },
      },
    );
    if (!res.ok) throw new HttpsError("internal", "PLACES_UPSTREAM_ERROR");
    const p = await res.json();
    return {
      placeId: p.id ?? "",
      name: p.displayName?.text ?? "",
      address: p.formattedAddress ?? "",
      lat: p.location?.latitude ?? 0,
      lng: p.location?.longitude ?? 0,
    };
  },
);
```

## Koin

```kotlin
// commonModule
single<PlacesRemoteDataSource> { PlacesRemoteDataSourceService(get()) }
```

Consumed by a use case (`GetPlaceSuggestionsUseCase`) or directly by the feature's repository — no local DB table needed; suggestions are ephemeral (remote-only strategy, `templates/repository/remote-only.kt.md`).

## Notes

- **Billing / session tokens:** generate ONE `sessionToken` (`idGenerator.generateId()`) when the user starts typing, reuse it for every autocomplete keystroke AND the final `placeDetails` call, then discard it. This groups the whole search into one billed session instead of per-keystroke charges.
- **Debounce in the ViewModel** (~300ms) before calling autocomplete — every keystroke is a billable upstream request; the server rate limit is the backstop, not the UX.
- **`X-Goog-FieldMask` is mandatory** on Place Details (New) and controls billing tier — request only the fields you map.
- **Google Maps UI (map views, markers, camera) is out of scope** for this skill — see "Out of Scope" in `SKILL.md`. Map rendering is a platform UI concern (Compose `MapView` interop / SwiftUI `Map`), not shared-module logic.
- Endpoint shapes verified against Places API (New) docs at authoring time — re-verify field names at generation time (`https://developers.google.com/maps/documentation/places/web-service/op-overview`).
