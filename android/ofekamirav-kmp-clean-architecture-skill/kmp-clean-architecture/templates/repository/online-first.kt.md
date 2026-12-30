# Repository — Online-First Strategy

Remote is source of truth. No sync state. When offline, calls fail and surface as `Result.Failure` whose message comes from the `ErrorParser` + `<Entity>ErrorMapper` pipeline (e.g. `UNAVAILABLE` → "Check your network connection and try again.").

**RemoteDataSource contract (unified — see `templates/remote-datasource.kt.md`):**
- `observe(uid): Flow<List<<Entity>>>` — domain models, parsing + snapshot-error swallowing inside the data source.
- Suspend CRUD returns `Result<T, Error>` — the data source catches → `ErrorParser.parse` → `<Entity>ErrorMapper` → `Result.Failure`. It never throws.

## Interface

```kotlin
interface <Entity>Repository {
    fun observeAll(): Flow<Result<List<<Entity>>, Error>>
    suspend fun getById(id: String): Result<<Entity>, Error>
    suspend fun create(entity: <Entity>): Result<<Entity>, Error>
    suspend fun update(entity: <Entity>): Result<<Entity>, Error>
    suspend fun delete(id: String): Result<Boolean, Error>
}
```

## Impl

```kotlin
class <Entity>RepositoryImpl(
    private val remote: <Entity>RemoteDataSource,
    private val sessionManager: SessionManager,
) : <Entity>Repository {

    @OptIn(ExperimentalCoroutinesApi::class)   // flatMapLatest
    override fun observeAll(): Flow<Result<List<<Entity>>, Error>> =
        sessionManager.observeUid().flatMapLatest { uid ->
            if (uid == null) flowOf(Result.Failure(<Entity>Error(message = "Not signed in")))
            else remote.observe(uid)
                .map<List<<Entity>>, Result<List<<Entity>>, Error>> { Result.Success(it) }
                .catch { emit(Result.Failure(<entity>Error(ErrorParser.parse(it), <Entity>Operation.FETCH))) }
        }

    // Remote returns Result with parsed + mapped errors. getById/create forward
    // as-is; update/delete need adapting — the unified RemoteDataSource contract
    // returns Result<Unit>, the repository contract returns the entity / Boolean.
    override suspend fun getById(id: String) = remote.getById(id)
    override suspend fun create(entity: <Entity>) = remote.create(entity.toDto())

    override suspend fun update(entity: <Entity>): Result<<Entity>, Error> =
        when (val r = remote.update(entity.toDto(), entity.id)) {
            is Result.Success -> Result.Success(entity)
            is Result.Failure -> r
        }

    override suspend fun delete(id: String): Result<Boolean, Error> =
        when (val r = remote.delete(id)) {
            is Result.Success -> Result.Success(true)
            is Result.Failure -> r
        }
}
```

## Notes

- No DAO. No sync state. Skip SqlDelight scaffolding for this feature.
- `update`/`delete` CANNOT be one-line forwards: `remote.update`/`remote.delete` return `Result<Unit, Error>` (unified contract) while the repository contract promises `Result<<Entity>, Error>` / `Result<Boolean, Error>` — forwarding directly is a compile error. Branch on the result as above (`Failure` forwards fine — it is `Result<Nothing, Error>`).
- No raw `Throwable.message` anywhere — the only `catch` (on the observe flow) routes through `ErrorParser` + `<Entity>ErrorMapper` via the `<entity>Error(parsed, op)` factory from `templates/error-handling.kt.md`.
- "Not signed in" is an authored user-facing message, not an exception leak.
