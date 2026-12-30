# Repository — Remote-Only

No local persistence. Every method hits remote directly.

**RemoteDataSource contract (unified — see `templates/remote-datasource.kt.md`):** `observe(uid): Flow<List<<Entity>>>` (domain models); suspend CRUD returns `Result<T, Error>` with errors already parsed + mapped inside the data source.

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

    override suspend fun getById(id: String) = remote.getById(id)
    override suspend fun create(entity: <Entity>) = remote.create(entity.toDto())

    // remote.update/delete return Result<Unit> (unified contract) — adapt to the
    // repository contract; a direct forward is a compile error.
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

Skip DAO/SqlDelight scaffolding entirely. `getById`/`create` forward `Result` untouched — the error pipeline already ran in the remote data source; `update`/`delete` only re-shape the success value (`Unit` → entity / `true`).
