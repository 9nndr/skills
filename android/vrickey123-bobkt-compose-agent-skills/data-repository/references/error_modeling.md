# Android Repository Error Modeling & Offline-First Architecture (`returnzero.dev` & *Now in Android*)

---

## 1. Domain Error Models vs. Exceptions vs. `kotlin.Result<T>`

**Question:**
> returnzero.dev, should a Repository emit domain error models, throw exceptions, or return a Kotlin Result<T>.failure?

**Answer:**
In modern Kotlin and Android architecture (including the system design patterns emphasized on **returnzero.dev**), **a Repository should emit typed domain error models** (wrapped in a custom sealed hierarchy or an `Either<Error, Data>` type) rather than throwing raw exceptions or returning Kotlin's standard `Result<T>`.

### Why Typed Domain Error Models Win
* **Explicit Contracts:** Returning a sealed interface or class (e.g., `Outcome<User, DataError>`) forces callers (Use Cases or ViewModels) to handle failure states at compile time via exhaustive `when` blocks.
* **Decoupled Infrastructure:** A Repository's job is to hide data-source details (Retrofit, Room, GraphQL). Mapping an `HttpException(401)` or `SQLiteConstraintException` into a clean `DomainError.Unauthorized` or `DomainError.Conflict` prevents network/database libraries from leaking into your UI or domain layers.
* **Performance & Clarity:** Domain errors represent expected, recoverable states (like "offline" or "not found") rather than catastrophic bugs, avoiding the stack-trace allocation overhead of exceptions.

### Why to Avoid `kotlin.Result<T>` in Repositories
* **Untyped Failures:** `kotlin.Result<T>` hardcodes its failure branch to `Throwable`. Callers lose compile-time type safety and have to inspect raw exceptions (`when (val e = result.exceptionOrNull())`) to figure out what went wrong.
* **Coroutine Cancellation Traps:** Wrapping `suspend` calls in `runCatching` (the standard way to create a `Result`) catches `CancellationException` by default, which breaks structured concurrency unless you manually rethrow it.
* **Intended Purpose:** Kotlin's standard `Result` was built primarily for internal coroutine machinery and wrapping third-party Java/Kotlin callbacks—not as a domain-layer modeling tool.

### When Throwing Exceptions Still Makes Sense
* **Unrecoverable Programmer Errors:** Reserve throwing exceptions (`IllegalStateException`, `IllegalArgumentException`) for broken invariants, misconfigured SDKs, or invalid arguments that represent bugs in your code rather than expected runtime failures.
* **Cancellation Propagation:** Always allow coroutine `CancellationException` to propagate freely up the call stack.

### Comparison Summary

| Approach | Type Safety | Layer Decoupling | Coroutine Safety | Best Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **Domain Error Models** (Sealed types / `Either`) | **High** (exhaustive `when`) | **High** (hides Retrofit/Room) | **Safe** (explicit mapping) | Repository & Use Case contracts |
| **`kotlin.Result<T>`** | **Low** (generic `Throwable`) | **Low** (leaks infra exceptions) | **Risky** (`runCatching` traps cancellation) | Wrapping low-level callbacks |
| **Throwing Exceptions** | **None** (unchecked in Kotlin) | **Low** (forces `try/catch` upstream) | **Native** (propagates automatically) | Programmer bugs & broken invariants |

### Recommended Repository Pattern
Define a shared sealed error hierarchy in your domain layer, catch specific infrastructure exceptions inside the Repository implementation, and map them before returning:

```kotlin
sealed interface DataError {
    enum class Network : DataError { NO_INTERNET, TIMEOUT, UNAUTHORIZED, SERVER_ERROR, UNKNOWN }
    enum class Local : DataError { DISK_FULL, NOT_FOUND, CORRUPTED }
}

sealed interface AppResult<out D, out E : DataError> {
    data class Success<out D>(val data: D) : AppResult<D, Nothing>
    data class Error<out E : DataError>(val error: E) : AppResult<Nothing, E>
}
```

---

## 2. Official Android Open Source Examples

**Question:**
> Can you link me to an official Android open source example?

**Answer:**
The primary official Google reference app demonstrating modern Android architecture, repositories, and sealed error/result modeling is **Now in Android (`android/nowinandroid`)**.

### Key Official Examples & Documentation
* **Now in Android (Primary Reference App):** Built entirely by the Android DevRel team using Kotlin, Coroutines, Flow, Hilt, and Jetpack Compose (`github.com/android/nowinandroid`).
  * **Architecture Guide:** The *Now in Android Architecture Learning Journey* (`docs/ArchitectureLearningJourney.md`) explains how repositories expose reactive `Flow` streams and how UI/domain states are modeled as sealed hierarchies (`Loading`, `Success`, `Error`) rather than throwing raw exceptions to the UI.
  * **Repository Implementation:** Check the `core/data` module inside the repository (e.g., `OfflineFirstNewsRepository` or `UserDataRepository`) to see how data sources are abstracted behind repository interfaces.
  * **Result Wrapper (`asResult()`):** Now in Android defines a custom sealed `Result<out T>` interface (`Success`, `Error`, `Loading`) in `core/common` and converts repository `Flow` streams via an `.asResult()` extension using `.catch { emit(Result.Error(it)) }` rather than using `kotlin.Result`.
* **Android Architecture Samples (`android/architecture-samples`):** Provides a smaller, focused To-Do app demonstrating the Repository pattern with local (Room) and remote data sources (`github.com/android/architecture-samples`).
* **Official Data Layer Docs:** The *Android Developers Data Layer Guide* (`developer.android.com/topic/architecture/data-layer`) outlines Google's official guidance on repository error handling, catching data-source exceptions, and mapping them into domain/UI-safe models.

*(Note: Google's `nowinandroid` uses a custom sealed `Result` wrapping `Throwable?` for simplicity in its sample streams, whereas `returnzero.dev` takes that pattern one step further for production/system-design rigor by replacing `Throwable?` with a strictly typed `DataError` sealed hierarchy.)*

---

## 3. How *Now in Android* Models `Result` Across Layers

**Question:**
> Can you show me exactly how the Now In Android app uses a Result wrapper for modeling domain errors from the network to repository to viewmodel?

**Answer:**
In **Now in Android (`android/nowinandroid`)**, the app uses an **offline-first architecture** where network errors and UI stream errors are intentionally separated. Instead of passing network errors directly from Retrofit to the ViewModel, the network layer syncs into a local Room database in the background, while the ViewModel wraps the local database `Flow` in a custom `Result` wrapper before mapping it to UI state.

### 1. The `Result` Wrapper (`:core:common`)
Now in Android defines its own sealed `Result` interface in `core/common/src/main/kotlin/com/google/samples/apps/nowinandroid/core/result/Result.kt` rather than using `kotlin.Result`. It also provides an `.asResult()` extension function for `Flow`:

```kotlin
sealed interface Result<out T> {
    data class Success<T>(val data: T) : Result<T>
    data class Error(val exception: Throwable) : Result<Nothing>
    data object Loading : Result<Nothing>
}

fun <T> Flow<T>.asResult(): Flow<Result<T>> = map<T, Result<T>> { Result.Success(it) }
    .onStart { emit(Result.Loading) }
    .catch { emit(Result.Error(it)) }
```
*Note: Because Flow's `.catch` operator only catches upstream exceptions and ignores downstream cancellation, it avoids the `CancellationException` trap of `runCatching`.*

### 2. Network to Repository (`:core:network` → `:core:data`)
Because Now in Android is offline-first, **Repositories do not return `Result`**. Instead, they split reads and writes/syncs:
1. **Network Layer (`RetrofitNiaNetwork`):** Executes standard Retrofit `suspend` calls. If the network fails (e.g., `IOException` or `HttpException`), Retrofit throws an exception.
2. **Sync Layer (`OfflineFirstNewsRepository.syncWith`):** Triggered by WorkManager (`SyncWorker`), this function calls the network data source, catches network/serialization exceptions via a helper (`suspendRunCatching`), and returns a `Boolean` indicating whether the sync succeeded—preventing background network failures from crashing the app.
3. **Read Stream (`OfflineFirstNewsRepository.getNewsResources`):** Exposes a clean, raw `Flow<List<NewsResource>>` backed directly by Room (`NewsResourceDao`).

```kotlin
// Inside OfflineFirstNewsRepository
override fun getNewsResources(query: NewsResourceQuery): Flow<List<NewsResource>> =
    newsResourceDao.getNewsResources(...)
        .map { it.map(PopulatedNewsResource::asExternalModel) }
```

### 3. Repository / UseCase to ViewModel (`:feature:*`)
The **`Result` wrapper is applied in the ViewModel** (or right after combining streams from Repositories/Use Cases):

```kotlin
// Inside TopicViewModel
val topicUiState: StateFlow<TopicUiState> =
    topicsRepository.getTopic(id = topicId)
        .asResult() // Wraps stream into Loading -> Success / Error
        .map { topicResult ->
            when (topicResult) {
                is Result.Success -> TopicUiState.Success(topicResult.data)
                is Result.Loading -> TopicUiState.Loading
                is Result.Error -> TopicUiState.Error // Mapped to UI-safe error state
            }
        }
        .stateIn(
            scope = viewModelScope,
            started = SharingStarted.WhileSubscribed(5_000),
            initialValue = TopicUiState.Loading,
        )
```

### Architectural Takeaway (NiA vs. `returnzero.dev`)
* **Now in Android's approach:** Best for **offline-first, stream-based** apps where the UI observes a local database (`Flow<T>`) and network failures are handled silently during background syncs. Its `Result.Error(Throwable)` is mainly a safeguard for unexpected database/stream failures.
* **`returnzero.dev`'s approach:** Best for **online-first or transactional** calls (like login, checkout, or form submission) where the Repository *must* communicate specific failure reasons (e.g., `InvalidCredentials`, `NetworkTimeout`) back to the ViewModel using a typed `DataError` sealed hierarchy instead of a generic `Throwable`.

---

## 4. The `returnzero.dev` Typed Domain Error Approach End-to-End

**Question:**
> Show me the return zero approach

**Answer:**
In the **returnzero.dev** system design approach, the **Repository owns error translation**. Instead of letting network or database exceptions bubble up—or wrapping generic `Throwable` objects—the Repository catches infrastructure failures at the boundary and returns a strictly typed **Domain Error** inside a custom `Outcome` / `Result` wrapper.

### 1. Domain Layer: Define Typed Errors & Result (`:domain`)
```kotlin
sealed interface RootError

sealed interface DataError : RootError {
    enum class Network : DataError {
        NO_INTERNET,
        REQUEST_TIMEOUT,
        UNAUTHORIZED,
        FORBIDDEN,
        NOT_FOUND,
        TOO_MANY_REQUESTS,
        SERVER_ERROR,
        SERIALIZATION,
        UNKNOWN
    }

    enum class Local : DataError {
        DISK_FULL,
        NOT_FOUND,
        CORRUPTED
    }
}

sealed interface AuthError : RootError {
    enum class Registration : AuthError {
        EMAIL_TAKEN,
        PASSWORD_TOO_WEAK
    }
}

sealed interface Result<out D, out E : RootError> {
    data class Success<out D>(val data: D) : Result<D, Nothing>
    data class Error<out E : RootError>(val error: E) : Result<Nothing, E>
}
```

### 2. Data Layer: Safe Network Helper (`:data`)
```kotlin
suspend inline fun <T> safeNetworkCall(
    crossinline execute: suspend () -> Response<T>
): Result<T, DataError.Network> {
    val response = try {
        execute()
    } catch (e: UnresolvedAddressException) { // or UnknownHostException
        return Result.Error(DataError.Network.NO_INTERNET)
    } catch (e: SocketTimeoutException) {
        return Result.Error(DataError.Network.REQUEST_TIMEOUT)
    } catch (e: SerializationException) {
        return Result.Error(DataError.Network.SERIALIZATION)
    } catch (e: CancellationException) {
        throw e // Never swallow coroutine cancellation
    } catch (e: Exception) {
        return Result.Error(DataError.Network.UNKNOWN)
    }

    return when (response.code()) {
        in 200..299 -> {
            val body = response.body()
            if (body != null) Result.Success(body)
            else Result.Error(DataError.Network.UNKNOWN)
        }
        401 -> Result.Error(DataError.Network.UNAUTHORIZED)
        403 -> Result.Error(DataError.Network.FORBIDDEN)
        404 -> Result.Error(DataError.Network.NOT_FOUND)
        408 -> Result.Error(DataError.Network.REQUEST_TIMEOUT)
        429 -> Result.Error(DataError.Network.TOO_MANY_REQUESTS)
        in 500..599 -> Result.Error(DataError.Network.SERVER_ERROR)
        else -> Result.Error(DataError.Network.UNKNOWN)
    }
}
```

### 3. Repository Implementation (`:data` implementing `:domain`)
```kotlin
// Domain Interface
interface AuthRepository {
    suspend fun login(email: String, password: String): Result<User, DataError.Network>
}

// Data Implementation
class AuthRepositoryImpl(
    private val api: AuthApi
) : AuthRepository {

    override suspend fun login(
        email: String,
        password: String
    ): Result<User, DataError.Network> {
        return when (val result = safeNetworkCall { api.login(LoginRequest(email, password)) }) {
            is Result.Success -> Result.Success(result.data.toDomainUser())
            is Result.Error -> Result.Error(result.error)
        }
    }
}
```

### 4. ViewModel & UI Mapping (`:presentation`)
```kotlin
class LoginViewModel(
    private val authRepository: AuthRepository
) : ViewModel() {

    private val _state = MutableStateFlow(LoginUiState())
    val state = _state.asStateFlow()

    fun onLoginClick(email: String, password: String) {
        viewModelScope.launch {
            _state.update { it.copy(isLoading = true, errorMessage = null) }

            when (val result = authRepository.login(email, password)) {
                is Result.Success -> {
                    _state.update { it.copy(isLoading = false, isLoggedIn = true) }
                }
                is Result.Error -> {
                    val messageRes = result.error.toStringRes()
                    _state.update { it.copy(isLoading = false, errorMessage = messageRes) }
                }
            }
        }
    }
}

// Clean extension in the UI layer
@StringRes
fun DataError.Network.toStringRes(): Int = when (this) {
    DataError.Network.NO_INTERNET -> R.string.error_no_internet
    DataError.Network.REQUEST_TIMEOUT -> R.string.error_timeout
    DataError.Network.UNAUTHORIZED -> R.string.error_invalid_credentials
    DataError.Network.TOO_MANY_REQUESTS -> R.string.error_rate_limited
    DataError.Network.SERVER_ERROR -> R.string.error_server
    DataError.Network.FORBIDDEN,
    DataError.Network.NOT_FOUND,
    DataError.Network.SERIALIZATION,
    DataError.Network.UNKNOWN -> R.string.error_unknown
}
```

### Why This Excels in System Design Interviews
1. **Strict Dependency Rule:** `:presentation` and `:domain` never import `retrofit2.HttpException` or `java.io.IOException`.
2. **Compile-Time Safety:** Adding a new error type (like `MAINTENANCE_MODE`) immediately triggers compiler errors anywhere errors aren't handled.
3. **One-Time Events vs. State:** Works cleanly for both `StateFlow` updates and one-off snackbar/navigation events (`Channel` / `SharedFlow`).

---

## 5. Combining Typed Errors with Reactive `Flow` Streams

**Question:**
> What about the Return Zero approach combined with a Flow? For example, suspend fun refreshForecast() and observeForecast: Flow. What are the return types and show me from network to repository to viewmodel.

**Answer:**
When combining the **returnzero.dev** typed error approach with reactive `Flow` streams (the classic **Offline-First / Single Source of Truth** pattern), you separate **fetching/syncing data** from **observing data**:
* **`suspend fun refreshForecast()` returns `EmptyResult<DataError.Network>`** (a typealias for `Result<Unit, DataError.Network>`). Since the network response writes directly to the local database, the caller only needs to know if the sync succeeded or failed with a typed network error.
* **`fun observeForecast()` returns `Flow<Result<Forecast, DataError.Local>>`** (or `Flow<Forecast?>` if local DB reads cannot fail meaningfully).

### 1. Domain Layer: Types & Repository Contract (`:domain`)
```kotlin
typealias EmptyResult<E> = Result<Unit, E>

interface WeatherRepository {
    // One-shot network sync -> writes to local DB
    suspend fun refreshForecast(city: String): EmptyResult<DataError.Network>

    // Reactive Single Source of Truth -> reads from local DB
    fun observeForecast(city: String): Flow<Result<Forecast, DataError.Local>>
}
```

### 2. Data Layer: Network, Local DB & Repository (`:data`)
```kotlin
class WeatherRepositoryImpl(
    private val api: WeatherApi,
    private val dao: ForecastDao
) : WeatherRepository {

    override suspend fun refreshForecast(city: String): EmptyResult<DataError.Network> {
        return when (val response = safeNetworkCall { api.getForecast(city) }) {
            is Result.Success -> {
                // Write fresh data to Room; this automatically triggers observeForecast()
                dao.upsertForecast(response.data.toEntity(city))
                Result.Success(Unit)
            }
            is Result.Error -> Result.Error(response.error)
        }
    }

    override fun observeForecast(city: String): Flow<Result<Forecast, DataError.Local>> {
        return dao.observeForecast(city)
            .map { entity ->
                if (entity != null) {
                    Result.Success(entity.toDomain())
                } else {
                    Result.Error(DataError.Local.NOT_FOUND)
                }
            }
            .catch { throwable ->
                // Flow's .catch automatically ignores downstream CancellationException
                emit(Result.Error(DataError.Local.CORRUPTED))
            }
    }
}
```

### 3. Presentation Layer: ViewModel (`:presentation`)
```kotlin
data class WeatherUiState(
    val forecast: Forecast? = null,
    val isRefreshing: Boolean = false,
    @StringRes val syncErrorMessage: Int? = null,
    @StringRes val localErrorMessage: Int? = null
)

class WeatherViewModel(
    private val city: String,
    private val repository: WeatherRepository
) : ViewModel() {

    private val _isRefreshing = MutableStateFlow(false)
    private val _syncError = MutableStateFlow<Int?>(null)

    // Combine the DB Flow with transient refresh/sync states
    val uiState: StateFlow<WeatherUiState> = combine(
        repository.observeForecast(city),
        _isRefreshing,
        _syncError
    ) { dbResult, isRefreshing, syncError ->
        when (dbResult) {
            is Result.Success -> WeatherUiState(
                forecast = dbResult.data,
                isRefreshing = isRefreshing,
                syncErrorMessage = syncError,
                localErrorMessage = null
            )
            is Result.Error -> WeatherUiState(
                forecast = null,
                isRefreshing = isRefreshing,
                syncErrorMessage = syncError,
                localErrorMessage = dbResult.error.toStringRes()
            )
        }
    }.stateIn(
        scope = viewModelScope,
        started = SharingStarted.WhileSubscribed(5_000),
        initialValue = WeatherUiState(isRefreshing = true)
    )

    init {
        refresh()
    }

    fun refresh() {
        viewModelScope.launch {
            _isRefreshing.value = true
            _syncError.value = null

            when (val result = repository.refreshForecast(city)) {
                is Result.Success -> {
                    // Nothing to assign manually — Room emits the new data into uiState!
                }
                is Result.Error -> {
                    // Keep stale forecast visible, show non-blocking error message
                    _syncError.value = result.error.toStringRes()
                }
            }

            _isRefreshing.value = false
        }
    }
}
```

---

## 6. Alternatives to `EmptyResult`

**Question:**
> Can that work without EmptyResult?

**Answer:**
**Yes, it works without `EmptyResult`—you can use `Result<Unit, DataError.Network>` directly or return a nullable `DataError.Network?`.**

`EmptyResult<E>` is purely a convenience `typealias` for `Result<Unit, E>` to avoid typing `Unit` repeatedly.

### Option 1: Use `Result<Unit, DataError.Network>` Directly (Recommended)
```kotlin
interface WeatherRepository {
    suspend fun refreshForecast(city: String): Result<Unit, DataError.Network>
    fun observeForecast(city: String): Flow<Result<Forecast, DataError.Local>>
}

override suspend fun refreshForecast(city: String): Result<Unit, DataError.Network> {
    return when (val response = safeNetworkCall { api.getForecast(city) }) {
        is Result.Success -> {
            dao.upsertForecast(response.data.toEntity(city))
            Result.Success(Unit)
        }
        is Result.Error -> Result.Error(response.error)
    }
}
```

### Option 2: Return `DataError.Network?` (Minimalist)
```kotlin
interface WeatherRepository {
    suspend fun refreshForecast(city: String): DataError.Network?
    fun observeForecast(city: String): Flow<Result<Forecast, DataError.Local>>
}

override suspend fun refreshForecast(city: String): DataError.Network? {
    return when (val response = safeNetworkCall { api.getForecast(city) }) {
        is Result.Success -> {
            dao.upsertForecast(response.data.toEntity(city))
            null
        }
        is Result.Error -> response.error
    }
}

// ViewModel Usage
fun refresh() {
    viewModelScope.launch {
        _isRefreshing.value = true
        _syncError.value = repository.refreshForecast(city)?.toStringRes()
        _isRefreshing.value = false
    }
}
```

---

## 7. Why Not Return `Unit` (Nothing at All)?

**Question:**
> Why return anything at all?

**Answer:**
Returning `Unit` (nothing at all) from `refreshForecast()` **works if your app treats sync errors as silent background failures**, which is how Google's *Now in Android* handles background WorkManager syncs.

However, **if your ViewModel triggered the refresh** (like a user pulling to refresh or loading a screen for the first time), returning nothing creates three practical problems:
1. **The UI Can't Tell the User Why Nothing Happened:** If the user pulls to refresh in airplane mode and `refreshForecast()` returns `Unit`, the spinner simply stops without explaining whether the sync succeeded with unchanged data or failed offline.
2. **You Lose Error-Specific Recovery Actions:** Different failures require different UI behavior (`NO_INTERNET` → offline banner/retry, `UNAUTHORIZED` → login redirect/token refresh, `TOO_MANY_REQUESTS` → temporary disable).
3. **Empty Cache Dead-Ends:** On a cold start with an empty cache and no network, `observeForecast()` emits `NOT_FOUND` while `refreshForecast()` fails silently, stranding the user on a blank screen instead of an actionable network error screen.

**When Returning `Unit` *Is* the Right Choice:** Fire-and-forget background tasks not initiated by the user, such as periodic `WorkManager` syncs or silent cache warm-ups.

---

## 8. Why `Flow<Result<...>>` Doesn't Update on Network Failure

**Question:**
> Wouldn't the Flow<Result<..>> update the UI?

**Answer:**
**No—because `observeForecast()` only watches the local database (Room), not the network call.**

When `refreshForecast()` fails over the network, nothing is written to the database. Since the database tables don't change, Room's `Flow` **never emits a new value**:
* **Success path:** `refreshForecast()` fetches JSON → writes to Room → Room detects a table change → `observeForecast()` automatically emits the updated `Result.Success(Forecast)`.
* **Failure path:** `refreshForecast()` fails with a timeout or `401` → **Room is untouched** → `observeForecast()` stays completely silent (still holding whatever old data—or empty state—it emitted earlier).

### Why You Shouldn't Pipe Network Errors Into the DB `Flow`
* **Repository-scoped state leaks across screens:** Storing a transient network error in a singleton Repository `StateFlow` causes Screen B to inherit Screen A's stale error when navigating.
* **Screen-scoped feedback belongs in the ViewModel:** Returning the error directly from `refreshForecast()` lets the initiating ViewModel own the error lifecycle (Snackbars, clearing on retry, screen-scoped state).

*(Exception: If you intentionally want a global, app-wide offline banner across all screens until the next successful sync, storing sync status in a Repository `StateFlow` is appropriate.)*

---

## 9. What `returnzero.dev` Suggests in Their Guide

**Question:**
> What does ReturnZero suggest in their guide exactly?

**Answer:**
In the `returnzero.dev` **Weather App design guide** (`returnzero.dev/study/mobile/design/weather-app`), **the architecture separates rendering from revalidation**, using a Room `Flow<Forecast>` for UI rendering alongside a discriminated `UiState` sealed interface in the ViewModel.

### 1. Six-Lane Architecture & Use Cases
* **UI:** `ForecastScreen` + `WeatherViewModel` exposing `StateFlow<UiState>`.
* **Domain:** Dedicated use cases (`ObserveForecast`, `RefreshForecast`, `ResolveLocation`).
* **Data:** `WeatherRepository` coordinating between local cache and remote data sources.
* **Local Storage:** `Room forecast_cache` + `L1 InMemory` cache.
* **Network / Background / Sensors:** `RemoteDataSource` (OkHttp + Retrofit), `RefreshWorker` (WorkManager), and `FusedLocationProviderClient`.

### 2. Stale-While-Revalidate (`ObserveForecast` & `RefreshForecast`)
* **Single Source of Truth:** Room exposes the `forecast_cache` table as an observable `Flow<Forecast>`. Any writer—initial load, pull-to-refresh, or WorkManager—updates the UI simply by upserting the database row.
* **Decoupled Refresh:** *"Render and revalidate are two independent decisions over one cached row."* `ObserveForecast` emits cached data immediately regardless of age, while `RefreshForecast` runs in parallel (or on pull-to-refresh) to fetch from `GET /v1/forecast` and write to Room.

### 3. Discriminated `UiState` (Honest Freshness & Offline Handling)
Instead of relying on a generic `Result` wrapper to drive the screen, the guide defines a screen-specific `sealed interface UiState`:

```kotlin
sealed interface UiState {
    data class Live(val forecast: Forecast) : UiState // fresh, online
    data class Cached(val forecast: Forecast, val refreshing: Boolean) : UiState
    data class Offline(val forecast: Forecast) : UiState // cached, no network
    data object Empty : UiState // no cache, no network
}
```
* **Why `Offline` is explicit:** If `RefreshForecast` fails because there is no network, the ViewModel avoids showing a spinner (*"a spinner is a promise that data is coming — offline it's a broken one"*) and transitions to `UiState.Offline(forecast)` to display the cached data alongside an offline banner and `fetchedAt` timestamp.
* **`Empty` is reserved:** `UiState.Empty` is only shown on a first run when both the local cache and the network are unavailable.
