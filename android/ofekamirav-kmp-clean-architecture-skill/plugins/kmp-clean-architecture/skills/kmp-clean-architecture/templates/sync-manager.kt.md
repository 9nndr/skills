# Sync Manager Template (standalone)

Use when a feature's sync outgrows the repository (conflict resolution, remote-deletion mirroring, pending-outbox retry). The repository stays a thin read/write facade; the sync manager owns **two long-running jobs** in the injected `applicationScope`.

**Location:**
- Interface: `shared/src/commonMain/kotlin/<pkg>/data/sync/<Entity>SyncManager.kt`
- Impl: `shared/src/commonMain/kotlin/<pkg>/data/sync/<Entity>SyncManagerImpl.kt`
- Conflict rule: `shared/src/commonMain/kotlin/<pkg>/data/sync/SyncDecision.kt`

## Interface

```kotlin
interface <Entity>SyncManager {

    /**
     * Starts realtime & pending sync for the current logged-in user.
     * No-op if no user or already running.
     */
    suspend fun start()

    /**
     * Stops all sync jobs (remote listener + pending uploader).
     * Call on logout / app close.
     */
    suspend fun stop()
}
```

## Conflict decision (own file — unit-testable)

```kotlin
// SyncDecision.kt — last-write-wins on updatedAt.
// >= (not >): on equal timestamps remote wins, so the echo of a successful
// upload settles the row back to the authoritative server copy.
internal fun shouldOverwriteLocalWithRemote(remote: <Entity>, existing: <Entity>?): Boolean =
    existing == null || remote.updatedAt >= existing.updatedAt
```

## Impl

`Instant`/`Clock` live in **`kotlin.time`** (kotlinx-datetime 0.7.0 removed its own copies) and are still `@ExperimentalTime` on Kotlin 2.2.x — either annotate the class or opt in module-wide:

```kotlin
// shared/build.gradle.kts
kotlin.sourceSets.all { languageSettings.optIn("kotlin.time.ExperimentalTime") }
```

```kotlin
import kotlin.time.Clock
import kotlin.time.Instant

class <Entity>SyncManagerImpl(
    private val local: <Entity>Dao,
    private val remote: <Entity>RemoteDataSource,
    private val sessionManager: SessionManager,
    private val applicationScope: CoroutineScope,   // named("app") — NOT viewModelScope
    private val syncErrorBus: SyncErrorBus,
    private val nowProvider: () -> Instant = { Clock.System.now() },
) : <Entity>SyncManager {

    private var remoteJob: Job? = null
    private var pendingJob: Job? = null

    override suspend fun start() {
        if (remoteJob?.isActive == true || pendingJob?.isActive == true) return
        val uid = sessionManager.getUid() ?: run {
            platformLogger("<Entity>Sync", "start() with no logged-in user, ignoring.")
            return
        }
        startRemoteListener(uid)
        startPendingUploader()
    }

    override suspend fun stop() {
        remoteJob?.cancel(); pendingJob?.cancel()
        remoteJob = null; pendingJob = null
    }

    // ----------------------
    // Job 1: Remote → Local
    // ----------------------

    private fun startRemoteListener(uid: String) {
        remoteJob = applicationScope.launch {
            remote.observe(uid)                              // Flow<List<<Entity>>>
                .catch { platformLogger("<Entity>Sync", it.message ?: "remote listener error") }
                .collect { remoteList ->
                    remoteList.forEach { applyRemote(it) }
                    deleteLocalMissingInRemote(remoteList)
                }
        }.also { job ->
            job.invokeOnCompletion { cause ->
                when (cause) {
                    null -> platformLogger("<Entity>Sync", "Remote listener finished")
                    is CancellationException -> platformLogger("<Entity>Sync", "Remote listener cancelled")
                    else -> platformLogger("<Entity>Sync", "Remote listener failed: ${cause.message}")
                }
            }
        }
    }

    private suspend fun applyRemote(remoteEntity: <Entity>) {
        val existing = local.getById(remoteEntity.id)

        // Never clobber un-uploaded local edits — PENDING_* rows belong to
        // the pending uploader, which will settle them to SYNCED.
        if (existing != null && existing.syncState != SyncState.SYNCED) return

        if (shouldOverwriteLocalWithRemote(remoteEntity, existing)) {
            local.transaction {
                local.upsertSyncedOnly(listOf(remoteEntity))
            }
        }
        // else: local is newer/equal — skip, the uploader will push it.
    }

    private suspend fun deleteLocalMissingInRemote(remoteList: List<<Entity>>) {
        val remoteIds = remoteList.map { it.id }.toSet()
        // Only SYNCED rows: a PENDING_CREATE row hasn't reached the server
        // yet, so "missing in remote" is expected, not a deletion.
        local.getAllOnce()
            .filter { it.id !in remoteIds && it.syncState == SyncState.SYNCED }
            .forEach { local.deleteFinalized(it.id) }
    }

    // ----------------------
    // Job 2: Local PENDING → Remote
    // ----------------------

    private fun startPendingUploader() {
        pendingJob = applicationScope.launch {
            local.observePendingSync()                       // Flow<List<<Entity>>>, event-based
                .catch { platformLogger("<Entity>Sync", it.message ?: "pending uploader error") }
                .collect { pending ->
                    if (pending.isEmpty()) return@collect
                    pending.forEach { entity ->
                        when (val r = remote.update(entity.toDto(), entity.id)) {
                            is Result.Success -> local.markSynced(entity.id)
                            is Result.Failure -> {
                                // Rollback the optimistic write + surface a toast.
                                local.revertUpdate(entity.id)
                                syncErrorBus.emit(
                                    SyncErrorEvent("sync", r.error?.message ?: "Sync failed")
                                )
                            }
                        }
                    }
                }
        }.also { job ->
            job.invokeOnCompletion { cause ->
                when (cause) {
                    null -> platformLogger("<Entity>Sync", "Pending uploader finished")
                    is CancellationException -> platformLogger("<Entity>Sync", "Pending uploader cancelled")
                    else -> platformLogger("<Entity>Sync", "Pending uploader failed: ${cause.message}")
                }
            }
        }
    }
}
```

## Start/Stop use cases (thin wrappers)

The shell `MainViewModel` never talks to sync managers directly — it invokes these:

```kotlin
class StartSyncsUseCase(
    private val <entity>SyncManager: <Entity>SyncManager,
    // one line per feature that syncs:
    // private val otherRepository: OtherRepository,
) {
    suspend operator fun invoke() {
        <entity>SyncManager.start()
        // otherRepository.startSync()
    }
}

class StopSyncsUseCase(
    private val <entity>SyncManager: <Entity>SyncManager,
) {
    suspend operator fun invoke() {
        <entity>SyncManager.stop()
    }
}
```

## Notes

- **`applicationScope`, never `viewModelScope`** — sync must survive screen changes and VM teardown; only logout/app-close stops it.
- `start()` is idempotent (guards on active jobs) and a no-op when signed out. Shell VM calls `StartSyncsUseCase` after auth resolves, `StopSyncsUseCase` on logout.
- Remote listener **skips rows whose local `sync_state` is `PENDING_*`** — combined with `upsertSyncedOnly`'s SQL guard (see `templates/sqldelight.kt.md`) this is the double lock against losing un-synced edits.
- `shouldOverwriteLocalWithRemote` lives in its own file so the conflict rule is unit-testable without coroutines or Firestore.
- Uploader failure path = rollback (`revertUpdate` / `rollbackPendingCreate` / `revertDelete` per op) + typed `SyncErrorBus` event; the UI collects the bus and shows a non-blocking toast.
- `nowProvider` injected for testability if you stamp `lastSyncedAt` on `markSynced`.
- RemoteDataSource follows the unified contract (`templates/remote-datasource.kt.md`): `observe(uid)` emits domain models, suspend calls return `Result` — the sync manager never needs try/catch around remote CRUD.
- Koin (`commonModule`):

```kotlin
single<<Entity>SyncManager> {
    <Entity>SyncManagerImpl(
        local = get(),
        remote = get(),
        sessionManager = get(),
        applicationScope = get(named("app")),
        syncErrorBus = get(),
    )
}
single { StartSyncsUseCase(get()) }
single { StopSyncsUseCase(get()) }
```
