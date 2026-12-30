# RemoteDataSource Template (gitlive Firebase)

**Location:**
- Interface: `shared/src/commonMain/kotlin/<pkg>/data/remote/datasource/<feat>/<Entity>RemoteDataSource.kt`
- Impl: `shared/src/commonMain/kotlin/<pkg>/data/remote/datasource/<feat>/<Entity>RemoteDataSourceService.kt`

**Unified contract — every repository template depends on exactly this:**
1. `observe(uid): Flow<List<<Entity>>>` — emits **domain models**. DTO parsing happens here; snapshot errors are swallowed (log + `emit(emptyList())`) so a Firestore error can never crash the flow on Native.
2. Every suspend method returns `Result<T, Error>` — catch → `ErrorParser.parse` → `<Entity>ErrorMapper` → `Result.Failure`. Never throws, except rethrowing `CancellationException`.

## Interface

```kotlin
package <pkg>.data.remote.datasource.<feat>

interface <Entity>RemoteDataSource {
    fun observe(uid: String): Flow<List<<Entity>>>
    suspend fun getById(id: String): Result<<Entity>, Error>
    suspend fun create(dto: <Entity>Dto, presetId: String? = null): Result<<Entity>, Error>
    suspend fun update(dto: <Entity>Dto, id: String): Result<Unit, Error>
    suspend fun delete(id: String): Result<Unit, Error>
}
```

## Service impl

```kotlin
package <pkg>.data.remote.datasource.<feat>

class <Entity>RemoteDataSourceService(
    private val firestore: FirebaseFirestore,
    private val functions: FirebaseFunctions,          // only if the feature calls Cloud Functions
    private val ioDispatcher: CoroutineDispatcher = Dispatchers.IO,
) : <Entity>RemoteDataSource {

    private val collection get() = firestore.collection("<entities>")

    // The error pipeline lives HERE (see templates/error-handling.kt.md).
    private fun to<Entity>Error(e: Throwable, operation: <Entity>Operation): <Entity>Error {
        val parsed = ErrorParser.parse(e)
        platformLogger("<Entity>Remote", "${operation.name} failed: code=${parsed.code} message=${parsed.rawMessage}")
        return <Entity>Error(
            message = <Entity>ErrorMapper.toUserMessage(parsed, operation),
            debugInfo = DebugErrorInfo(code = parsed.code, rawMessage = parsed.rawMessage),
        )
    }

    override fun observe(uid: String): Flow<List<<Entity>>> =
        collection
            .where { "ownerId" equalTo uid }        // or: "participantsIds" contains uid
            .snapshots()
            .map { snapshot ->
                snapshot.documents.mapNotNull { doc ->
                    try {
                        doc.data<<Entity>Dto>().toDomain(doc.id)
                    } catch (e: Throwable) {
                        // One malformed document must not kill the stream.
                        platformLogger("<Entity>Remote", "Failed to parse ${doc.id}: ${e.message}")
                        null
                    }
                }
            }
            // Swallow snapshot errors (e.g. permission-denied on logout)
            // to prevent an uncaught crash on Kotlin/Native.
            .catch { e ->
                platformLogger("<Entity>Remote", "observe snapshot error: ${e.message}")
                emit(emptyList())
            }

    override suspend fun getById(id: String): Result<<Entity>, Error> = withContext(ioDispatcher) {
        try {
            val snap = collection.document(id).get()
            if (!snap.exists) {
                Result.Failure(<Entity>Error(message = "Not found"))   // authored message
            } else {
                Result.Success(snap.data<<Entity>Dto>().toDomain(id))
            }
        } catch (ce: CancellationException) { throw ce }
        catch (e: Throwable) { Result.Failure(to<Entity>Error(e, <Entity>Operation.GET_BY_ID)) }
    }

    override suspend fun create(dto: <Entity>Dto, presetId: String?): Result<<Entity>, Error> =
        withContext(ioDispatcher) {
            try {
                // Keep the doc id stable across local + remote: reuse the caller's
                // id (optimistic offline-first flow — the local PENDING_CREATE row
                // then just flips to SYNCED, no delete+reinsert dance), or mint a
                // new Firestore doc id.
                val docId = presetId?.takeIf { it.isNotBlank() } ?: collection.document.id
                collection.document(docId).set(dto)
                Result.Success(dto.toDomain(docId))
            } catch (ce: CancellationException) { throw ce }
            catch (e: Throwable) { Result.Failure(to<Entity>Error(e, <Entity>Operation.UPSERT)) }
        }

    override suspend fun update(dto: <Entity>Dto, id: String): Result<Unit, Error> =
        withContext(ioDispatcher) {
            try {
                collection.document(id).set(dto, merge = true)
                Result.Success(Unit)
            } catch (ce: CancellationException) { throw ce }
            catch (e: Throwable) { Result.Failure(to<Entity>Error(e, <Entity>Operation.UPSERT)) }
        }

    override suspend fun delete(id: String): Result<Unit, Error> = withContext(ioDispatcher) {
        try {
            collection.document(id).delete()
            Result.Success(Unit)
        } catch (ce: CancellationException) { throw ce }
        catch (e: Throwable) { Result.Failure(to<Entity>Error(e, <Entity>Operation.DELETE)) }
    }
}
```

## One-shot fetchAll (hybrid strategy)

The hybrid repository's `refresh()` (`templates/repository/hybrid.kt.md`) needs a one-shot get, not the realtime stream. Add this to the interface for hybrid features (hybrid features can skip `observe` entirely):

```kotlin
// Interface addition:
suspend fun fetchAll(uid: String): Result<List<<Entity>>, Error>

// Impl:
override suspend fun fetchAll(uid: String): Result<List<<Entity>>, Error> = withContext(ioDispatcher) {
    try {
        val snapshot = collection.where { "ownerId" equalTo uid }.get()
        Result.Success(snapshot.documents.mapNotNull { doc ->
            runCatching { doc.data<<Entity>Dto>().toDomain(doc.id) }.getOrNull()
        })
    } catch (ce: CancellationException) { throw ce }
    catch (e: Throwable) { Result.Failure(to<Entity>Error(e, <Entity>Operation.FETCH)) }
}
```

## Cloud Function call (server-owned business logic)

When an operation has server-side rules (fees, status checks, multi-doc writes), call a Cloud Function instead of writing documents directly:

```kotlin
override suspend fun approve(id: String): Result<Unit, Error> = try {
    val payload = hashMapOf("id" to id)
    functions.httpsCallable("approve<Entity>").invoke(payload)
    Result.Success(Unit)
} catch (ce: CancellationException) { throw ce }
catch (e: Throwable) { Result.Failure(to<Entity>Error(e, <Entity>Operation.APPROVE)) }

// With a typed response:
override suspend fun initiate(id: String): Result<<Feature>Response, Error> = try {
    val result = functions.httpsCallable("initiate<Entity>").invoke(<Feature>RequestDto(id))
    val dto: <Feature>ResponseDto = result.data()
    Result.Success(dto.toDomain())
} catch (ce: CancellationException) { throw ce }
catch (e: Throwable) { Result.Failure(to<Entity>Error(e, <Entity>Operation.INITIATE)) }
```

## Notes

- `<Entity>Dto` is `@Serializable`; the document id is NOT stored in the DTO — `toDomain(doc.id)` injects it from the document reference.
- `observe` returns domain models, not `Result` — a realtime stream must stay alive across transient errors. Hard failures belong to one-shot suspend calls.
- One-shot document queries: `collection.where { ... }.get()` then `snapshot.documents.mapNotNull { runCatching { it.data<<Entity>Dto>().toDomain(it.id) }.getOrNull() }`.
- `to<Entity>Error` is the single choke point: `ErrorParser` (global) + `<Entity>ErrorMapper` (per feature) + `DebugErrorInfo` for logging. Never return raw `Throwable.message`.
- Koin: `single<<Entity>RemoteDataSource> { <Entity>RemoteDataSourceService(get(), get()) }` in `commonModule`.
- gitlive `firebase-firestore` / `firebase-functions` versions: <<VERIFY_LATEST>>.
