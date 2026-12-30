# Repository — Hybrid Strategy (cache + remote)

Local cache with a freshness stamp; remote authoritative on conflict. Reads emit cached data immediately, then refresh from remote and re-emit. Writes are write-through (remote first, then cache). No `sync_state` columns — the cache never holds unsynced local edits.

Best for: read-heavy features with occasional writes (catalogs, profiles, reference data).

**RemoteDataSource contract (unified — see `templates/remote-datasource.kt.md`):**
- `fetchAll(uid): Result<List<<Entity>>, Error>` — one-shot get used by `refresh()` (hybrid does NOT need the realtime `observe` stream; add `fetchAll` to the data source per the "One-shot fetchAll" section of `templates/remote-datasource.kt.md`).
- Suspend CRUD returns `Result<T, Error>` — the data source catches → `ErrorParser.parse` → `<Entity>ErrorMapper` → `Result.Failure`. It never throws.

## Interface

```kotlin
interface <Entity>Repository {
    /** Emits cached data first (may be stale), then fresh data after refresh. */
    fun observeAll(): Flow<Result<List<<Entity>>, Error>>
    suspend fun refresh(): Result<Boolean, Error>
    suspend fun create(entity: <Entity>): Result<<Entity>, Error>
    suspend fun update(entity: <Entity>): Result<<Entity>, Error>
    suspend fun delete(id: String): Result<Boolean, Error>
}
```

## Cache table (`.sq`)

No sync columns — only a freshness stamp:

```sql
CREATE TABLE <entity> (
    id TEXT NOT NULL PRIMARY KEY,
    -- domain columns...
    cached_at INTEGER NOT NULL   -- epoch millis of last remote refresh
);

selectAll:
SELECT * FROM <entity>;

oldestCacheStamp:
SELECT MIN(cached_at) FROM <entity>;

upsert:
INSERT OR REPLACE INTO <entity> (id, /* ... */, cached_at) VALUES (?, /* ... */, ?);

deleteAll:
DELETE FROM <entity>;

deleteById:
DELETE FROM <entity> WHERE id = ?;
```

## DAO wrapper

Same style as the offline-first DAO (`templates/sqldelight.kt.md`) but much smaller. Note the aggregate query: SqlDelight wraps `SELECT MIN(...)` in a generated row type — unwrap its field:

```kotlin
class <Entity>Dao(private val queries: <Entity>Queries) {

    fun observeAll(): Flow<List<<Entity>>> =
        queries.selectAll().asFlow().mapToList(Dispatchers.Default)
            .map { rows -> rows.map { it.toDomain() } }

    suspend fun oldestCacheStamp(): Long? =
        queries.oldestCacheStamp().executeAsOneOrNull()?.MIN

    fun upsert(entity: <Entity>, cachedAt: Long) =
        queries.upsert(entity.id, /* domain columns... */, cachedAt)

    fun deleteAll() = queries.deleteAll()
    fun deleteById(id: String) = queries.deleteById(id)

    fun transaction(block: () -> Unit) = queries.transaction { block() }
}
```

## Impl

```kotlin
class <Entity>RepositoryImpl(
    private val local: <Entity>Dao,
    private val remote: <Entity>RemoteDataSource,
    private val sessionManager: SessionManager,
    private val clock: () -> Long,                 // inject; no direct system-time calls in tests
    private val ttlMillis: Long = 15 * 60 * 1000,  // per-feature tuning
) : <Entity>Repository {

    // Cache-then-fresh: UI renders instantly from cache; refresh() re-populates it.
    override fun observeAll(): Flow<Result<List<<Entity>>, Error>> =
        local.observeAll()
            .onStart { if (isStale()) refresh() }   // best-effort freshness check
            .map<List<<Entity>>, Result<List<<Entity>>, Error>> { Result.Success(it) }
            .catch { emit(Result.Failure(<entity>Error(ErrorParser.parse(it), <Entity>Operation.FETCH))) }

    override suspend fun refresh(): Result<Boolean, Error> {
        val uid = sessionManager.getUid()
            ?: return Result.Failure(<Entity>Error(message = "Not signed in"))
        return when (val r = remote.fetchAll(uid)) {
            is Result.Success -> {
                val now = clock()
                local.transaction {
                    local.deleteAll()                       // remote is authoritative
                    r.data.orEmpty().forEach { local.upsert(it, cachedAt = now) }
                }
                Result.Success(true)
            }
            is Result.Failure -> r   // already parsed + mapped by the data source
        }
    }

    // Write-through: remote first; update cache only on success.
    override suspend fun create(entity: <Entity>): Result<<Entity>, Error> =
        when (val r = remote.create(entity.toDto())) {
            is Result.Success -> {
                r.data?.let { local.upsert(it, cachedAt = clock()) }
                r
            }
            is Result.Failure -> r
        }

    // remote.update returns Result<Unit> (unified contract) — on success cache
    // the entity we sent (write-through) and return it; forwarding `r` directly
    // is a compile error (Unit is not <Entity>).
    override suspend fun update(entity: <Entity>): Result<<Entity>, Error> =
        when (val r = remote.update(entity.toDto(), entity.id)) {
            is Result.Success -> {
                local.upsert(entity, cachedAt = clock())
                Result.Success(entity)
            }
            is Result.Failure -> r
        }

    override suspend fun delete(id: String): Result<Boolean, Error> =
        when (val r = remote.delete(id)) {
            is Result.Success -> {
                local.deleteById(id)
                Result.Success(true)
            }
            is Result.Failure -> r
        }

    private suspend fun isStale(): Boolean {
        val oldest = local.oldestCacheStamp() ?: return true   // empty cache = stale
        return clock() - oldest > ttlMillis
    }
}
```

## Notes

- **No optimistic writes here.** If a write must appear instantly and survive offline, that feature is offline-first — use `templates/repository/offline-first.kt.md` instead. Hybrid keeps cache = last confirmed remote state, so there is nothing to roll back.
- **Remote authoritative on conflict**: `refresh()` wipes and re-populates the cache; never merge local edits into it.
- TTL is per-feature. Use `Long.MAX_VALUE` for manual-refresh-only (pull-to-refresh calls `refresh()` directly).
- The `onStart` refresh is best-effort — a failed background refresh still leaves cached data on screen; surface failures via the `refresh()` return value when the user explicitly pulls to refresh.
- No raw `Throwable.message` — the only `catch` routes through `ErrorParser` + `<Entity>ErrorMapper` (see `templates/error-handling.kt.md`).
