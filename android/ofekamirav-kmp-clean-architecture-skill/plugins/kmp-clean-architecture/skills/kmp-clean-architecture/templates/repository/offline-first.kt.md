# Repository — Offline-First Strategy

**Location:**
- Interface: `shared/src/commonMain/kotlin/<pkg>/domain/repository/<Entity>Repository.kt`
- Impl: `shared/src/commonMain/kotlin/<pkg>/data/repository/<Entity>RepositoryImpl.kt`

**RemoteDataSource contract (unified — see `templates/remote-datasource.kt.md`):**
- `observe(uid): Flow<List<<Entity>>>` — emits domain models; DTO parsing and snapshot-error swallowing happen inside the data source.
- Suspend CRUD returns `Result<T, Error>` — the data source catches, runs `ErrorParser.parse` + `<Entity>ErrorMapper`, and wraps in `Result.Failure`. It never throws (except rethrowing `CancellationException`).

## Interface (domain)

```kotlin
package <pkg>.domain.repository

interface <Entity>Repository {
    val firstSyncComplete: StateFlow<Boolean>
    fun observeAll(): Flow<Result<List<<Entity>>, Error>>
    suspend fun getById(id: String): Result<<Entity>, Error>
    suspend fun create(entity: <Entity>): Result<<Entity>, Error>
    suspend fun update(entity: <Entity>): Result<<Entity>, Error>
    suspend fun delete(id: String): Result<Boolean, Error>
    suspend fun startSync()
    suspend fun stopSync()
}
```

## Impl (data)

```kotlin
package <pkg>.data.repository

class <Entity>RepositoryImpl(
    private val remote: <Entity>RemoteDataSource,
    private val local: <Entity>Dao,
    private val sessionManager: SessionManager,
    private val applicationScope: CoroutineScope,
    private val idGenerator: IdGenerator,
    private val syncErrorBus: SyncErrorBus,
) : <Entity>Repository {

    private val _firstSyncComplete = MutableStateFlow(false)
    override val firstSyncComplete: StateFlow<Boolean> = _firstSyncComplete

    private var syncJob: Job? = null

    override fun observeAll(): Flow<Result<List<<Entity>>, Error>> = flow {
        val uid = sessionManager.getUid().orEmpty()
        local.observeByOwner(uid)
            .map<List<<Entity>>, Result<List<<Entity>>, Error>> { Result.Success(it) }
            .catch { emit(Result.Failure(<entity>Error(ErrorParser.parse(it), <Entity>Operation.FETCH))) }
            .collect { emit(it) }
    }

    override suspend fun getById(id: String): Result<<Entity>, Error> =
        local.getById(id)?.let { Result.Success(it) }
            // Authored user-facing message — allowed. Raw Throwable.message is not.
            ?: Result.Failure(<Entity>Error(message = "Not found locally"))

    // remote.* never throws (unified contract) — branch on Result, no try/catch needed.
    override suspend fun create(entity: <Entity>): Result<<Entity>, Error> {
        val opId = idGenerator.generateId()
        val pending = entity.copy(syncState = SyncState.PENDING_CREATE)
        local.insertPendingCreate(pending, opId)

        applicationScope.launch {
            when (val r = remote.create(pending.toDto(), presetId = pending.id)) {
                is Result.Success -> local.markSynced(entity.id)
                is Result.Failure -> {
                    local.rollbackPendingCreate(opId)
                    syncErrorBus.emit(SyncErrorEvent("create", r.error?.message ?: "Create failed"))
                }
            }
        }
        return Result.Success(pending)
    }

    override suspend fun update(entity: <Entity>): Result<<Entity>, Error> {
        val opId = idGenerator.generateId()
        local.snapshotForRollback(entity.id)
        local.markPendingUpdate(entity, opId)

        applicationScope.launch {
            when (val r = remote.update(entity.toDto(), entity.id)) {
                is Result.Success -> local.markSynced(entity.id)
                is Result.Failure -> {
                    local.revertUpdate(entity.id)
                    syncErrorBus.emit(SyncErrorEvent("update", r.error?.message ?: "Update failed"))
                }
            }
        }
        return Result.Success(entity)
    }

    override suspend fun delete(id: String): Result<Boolean, Error> {
        local.markPendingDelete(id)
        applicationScope.launch {
            when (val r = remote.delete(id)) {
                is Result.Success -> local.deleteFinalized(id)
                is Result.Failure -> {
                    local.revertDelete(id)
                    syncErrorBus.emit(SyncErrorEvent("delete", r.error?.message ?: "Delete failed"))
                }
            }
        }
        return Result.Success(true)
    }

    override suspend fun startSync() {
        if (syncJob?.isActive == true) return
        val userId = sessionManager.getUid() ?: return
        syncJob = applicationScope.launch {
            remote.observe(userId)
                .catch {
                    val msg = <Entity>ErrorMapper.toUserMessage(ErrorParser.parse(it), <Entity>Operation.FETCH)
                    syncErrorBus.emit(SyncErrorEvent("sync", msg))
                }
                .collect { remoteList ->
                    local.transaction {
                        local.upsertSyncedOnly(remoteList)
                    }
                    _firstSyncComplete.value = true
                }
        }
    }

    override suspend fun stopSync() { syncJob?.cancel(); syncJob = null }
}
```

## Notes

- `applicationScope` injected from `coroutineModule` so writes survive VM cancellation.
- `<entity>Error(parsed, op)` is the factory from `templates/error-handling.kt.md` — never surface `Throwable.message` to the UI.
- `SyncErrorBus` is **typed** (not `MutableSharedFlow<String>`):

```kotlin
class SyncErrorBus {
    private val _events = MutableSharedFlow<SyncErrorEvent>(
        replay = 0, extraBufferCapacity = 16, onBufferOverflow = BufferOverflow.DROP_OLDEST,
    )
    val events: SharedFlow<SyncErrorEvent> = _events.asSharedFlow()

    private val _successes = MutableSharedFlow<SyncSuccessEvent>(
        replay = 0, extraBufferCapacity = 16, onBufferOverflow = BufferOverflow.DROP_OLDEST,
    )
    val successes: SharedFlow<SyncSuccessEvent> = _successes.asSharedFlow()

    fun emit(event: SyncErrorEvent) { _events.tryEmit(event) }
    fun emitSuccess(event: SyncSuccessEvent) { _successes.tryEmit(event) }
}

data class SyncErrorEvent(val operation: String, val message: String)
data class SyncSuccessEvent(val operation: String, val message: String)
```

  Fire-and-forget: `tryEmit` + `DROP_OLDEST` means no suspension and no unbounded buffer; if no collector is active the events drop.
- `local.transaction { ... }` atomic during remote→local sync.
- `upsertSyncedOnly` **must skip rows whose `sync_state` is `PENDING_*`** — see `templates/sqldelight.kt.md`. Otherwise a remote snapshot arriving between an optimistic local write and its upload silently clobbers the user's edit (data loss).
- When sync logic grows (conflict resolution, tombstones, retry), extract the jobs into a standalone sync manager — see `templates/sync-manager.kt.md`.
