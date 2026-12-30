# AI/LLM Proxy Template

LLM calls (Gemini, Claude, OpenAI...) go through Cloud Functions. The SDK and API key live **only** server-side; the client calls a callable through an api class and caches results locally in SqlDelight.

```
client GeminiApi(functions) ──callable──> Functions: gate -> RAG retrieve -> LLM (retry)
       |                                           -> server cache (TTL) -> validated JSON
       v
SqlDelight prediction cache (keyed by inputs) -> repository decides fetch vs reuse
```

## Server — proxy callable

```ts
const LLM_API_KEY = defineSecret("LLM_API_KEY");

export const getRecommendations = onCall(
  { secrets: [LLM_API_KEY], timeoutSeconds: 60, memory: "512MiB" },
  async (request) => {
    if (!request.auth) throw new HttpsError("unauthenticated", "Must be signed in");
    const { userProfile, items, inputs } = request.data;

    // Precondition gates — stable codes the client maps to typed errors + UI CTAs.
    // Defense-in-depth: client gates first (domain rule), server re-checks.
    if (!userProfile?.fieldA || !userProfile?.fieldB) {
      throw new HttpsError("failed-precondition", "incomplete_profile");
    }
    if (!Array.isArray(inputs) || inputs.length === 0) {
      throw new HttpsError("invalid-argument", "inputs must be a non-empty array");
    }

    // Server cache with TTL (in-memory Map per instance; Firestore for cross-instance)
    const cacheKey = `static-${userProfile.fieldA}-${userProfile.fieldB}-${items[0].id}`;
    const cached = getCachedResult(cacheKey);          // TTL check inside, e.g. 1h
    if (cached) return cached;

    const model = new LlmSdk(LLM_API_KEY.value()).getModel({
      model: MODEL_NAME,
      generationConfig: { responseMimeType: "application/json", responseSchema: {/* strict schema */} },
    });

    const result = await callLlmWithRetry(() => model.generate(prompt), "recommend", 3);
    // callLlmWithRetry: retry ONLY on 429/quota/timeout, exponential backoff 1s/2s/4s;
    // non-retryable errors rethrow immediately. Track token usage fire-and-forget.

    const json = safeJsonParse(result.text());
    // Post-validate: clamp scores, enforce locked IDs, sanitize text, fall back to
    // deterministic output if the LLM response is unusable. Never trust raw LLM JSON.

    setCacheResult(cacheKey, json);
    return json;
  }
);
```

## Client — api class + typed precondition errors

```kotlin
// data/remote/api/GeminiApi.kt — takes FirebaseFunctions, never an LLM SDK
class GeminiApi(private val functions: FirebaseFunctions) {

    private fun toGeminiError(e: Throwable, op: GeminiOperation): GeminiError {
        val parsed = ErrorParser.parse(e)
        // Map server precondition codes -> typed flags that drive UI CTAs
        if (parsed.rawMessage.orEmpty().contains("incomplete_profile", ignoreCase = true)) {
            return GeminiError(
                message = "Complete your profile to unlock AI recommendations.",
                debugInfo = DebugErrorInfo(code = parsed.code, rawMessage = parsed.rawMessage),
                isIncompleteProfile = true,   // UI shows Complete-Profile CTA, not a failure toast
            )
        }
        return GeminiError(GeminiErrorMapper.toUserMessage(parsed, op), DebugErrorInfo(code = parsed.code))
    }

    suspend fun fetchRecommendations(request: RecommendationsRequest): Result<List<Prediction>, GeminiError> = try {
        val result = functions.httpsCallable("getRecommendations").invoke(request)   // @Serializable request
        val response = result.data<RecommendationsResponse>()                        // DTO, not Map
        Result.Success(response.predictions.map { it.toDomain() })
    } catch (e: CancellationException) { throw e }
    catch (t: Throwable) { Result.Failure(toGeminiError(t, GeminiOperation.FETCH_RECOMMENDATIONS)) }
}
```

```kotlin
data class GeminiError(
    override val message: String,
    override val debugInfo: DebugErrorInfo? = null,
    val isIncompleteProfile: Boolean = false,   // one Boolean per server precondition code
) : Error
```

## Client — local prediction cache in SqlDelight

Predictions are expensive; cache them keyed by their inputs and regenerate only when inputs change.

```sql
-- commonMain/sqldelight/.../prediction.sq
CREATE TABLE PredictionEntity (
    predictionID INTEGER PRIMARY KEY AUTOINCREMENT,
    userID TEXT NOT NULL,
    itemID TEXT,
    inputDate TEXT NOT NULL,          -- cache-key columns = the callable's inputs
    inputLat REAL NOT NULL,
    inputLng REAL NOT NULL,
    score INTEGER NOT NULL,
    description TEXT NOT NULL,
    inputsFingerprint TEXT            -- hash of remaining inputs (e.g. item-set fingerprint)
);

getPrediction:
SELECT * FROM PredictionEntity
WHERE userID = ? AND inputDate = ? AND inputLat = ? AND inputLng = ?;

deletePredictionsOlderThan:
DELETE FROM PredictionEntity WHERE inputDate < ?;
```

DAO upserts on the natural key (check-then-update/insert), exposes `getPrediction(inputs)`. Repository flow:

1. Compute the current inputs fingerprint (profile fields + item set + date/location).
2. `dao.getPrediction(...)` — hit with matching fingerprint? Return it, no network.
3. Miss or fingerprint changed (item added/removed, profile edited)? Call `GeminiApi`, upsert results, prune stale rows (`deletePredictionsOlderThan(today)`).

**Regeneration triggers** are explicit domain events, not TTL alone: quiver/profile mutation invalidates the fingerprint; date/location change misses the key naturally.

## RAG context enrichment (server-side)

When answers should be grounded in past data, the vector store (e.g. Qdrant) lives next to the proxy — the client is completely unaware.

```ts
// rag/ragContext.ts — called INSIDE the callable, before prompt assembly
export async function getRAGContext(inputs): Promise<string> {
  try {
    const queryText = renderInputsAsSentence(inputs);
    const vector = (await embedModel.embedContent(queryText)).embedding.values;   // LLM embedding model
    const hits = await qdrant.search(COLLECTION, { vector, limit: 3, with_payload: true });
    if (!hits.length) return "";
    return `PAST SIMILAR CASES (reference only):\n${hits.map((h, i) => `${i + 1}. ${h.payload.text}`).join("\n")}`;
  } catch (e) {
    logger.error("getRAGContext failed:", e?.message);
    return "";   // RAG is enrichment — NEVER fail the request over it
  }
}
```

Secrets `QDRANT_URL` / `QDRANT_API_KEY` via `defineSecret`, declared on the callable. The retrieved context is appended to the prompt; the callable's request/response contract is unchanged, so RAG can be added or removed without touching the KMP client.
