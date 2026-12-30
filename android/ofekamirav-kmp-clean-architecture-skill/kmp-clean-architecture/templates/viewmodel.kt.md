# ViewModel + State + Event + UseCases Bundle

**Location:** `shared/src/commonMain/kotlin/<pkg>/features/<feat>/`

Files:
- `<Feature>State.kt`
- `<Feature>Event.kt`
- `<Feature>UseCases.kt`
- `<Feature>ViewModel.kt`

## Which option?

| Situation | Choose |
| --- | --- |
| New project (default) | **Option A — Modern** (androidx `ViewModel` in commonMain) |
| Shared code must stay free of androidx dependencies | Option B — Legacy |
| Matching an existing codebase built on a custom `BaseViewModel` (e.g. the distilled source project) | Option B — Legacy |

---

## Option A — Modern (recommended): androidx ViewModel in commonMain

Google's official KMP `ViewModel`. Shared ViewModels extend `androidx.lifecycle.ViewModel` **directly in commonMain** — real `viewModelScope` on ALL platforms, no manual scope wiring, no custom `clear()` (override `onCleared()` if you need teardown hooks). `SavedStateHandle` is also available multiplatform if you need process-death-safe state on Android.

**`shared/build.gradle.kts`** (commonMain):
```kotlin
// Verified <YYYY-MM-DD> via https://central.sonatype.com/artifact/org.jetbrains.androidx.lifecycle/lifecycle-viewmodel
commonMain.dependencies {
    implementation("org.jetbrains.androidx.lifecycle:lifecycle-viewmodel:<<VERIFY_LATEST>>")
    // Only if shared Compose UI consumes ViewModels via viewModel()/koinViewModel():
    implementation("org.jetbrains.androidx.lifecycle:lifecycle-viewmodel-compose:<<VERIFY_LATEST>>")
}
```

**`<Feature>ViewModel.kt`** (commonMain — no BaseViewModel needed):
```kotlin
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope

class <Feature>ViewModel(
    private val useCases: <Feature>UseCases,
) : ViewModel() {

    private val _uiState = MutableStateFlow<<Feature>State>(<Feature>State.Loading)
    val uiState: StateFlow<<Feature>State> = _uiState.asStateFlow()

    private val _events = Channel<String>(Channel.BUFFERED)
    val events = _events.receiveAsFlow()

    init { observe() }

    private fun observe() {
        viewModelScope.launch {
            useCases.observe()
                .catch { _uiState.value = <Feature>State.Error(it.message ?: "Unknown") }
                .collect { result ->
                    _uiState.value = when (result) {
                        is Result.Success -> <Feature>State.Loaded(result.data ?: emptyList())
                        is Result.Failure -> <Feature>State.Error(result.error?.message ?: "Unknown")
                    }
                }
        }
    }

    fun onEvent(event: <Feature>Event) {
        when (event) {
            <Feature>Event.Refresh -> observe()
            is <Feature>Event.Create -> create(event.input)
            is <Feature>Event.Delete -> delete(event.id)
            is <Feature>Event.ItemClicked -> {}
        }
    }

    private fun create(input: <Entity>Input) = viewModelScope.launch {
        when (val r = useCases.create(input)) {
            is Result.Success -> _events.send("Created")
            is Result.Failure -> _events.send(r.error?.message ?: "Error")
        }
    }

    private fun delete(id: String) = viewModelScope.launch {
        when (val r = useCases.delete(id)) {
            is Result.Success -> _events.send("Deleted")
            is Result.Failure -> _events.send(r.error?.message ?: "Error")
        }
    }
}
```

**iOS consumption (SKIE + Swift wrapper):**
- SKIE still bridges `StateFlow` → `AsyncSequence` exactly as before — the Swift `ObservableObject` wrapper pattern is unchanged.
- On iOS there is no lifecycle owner: **the VM lives as long as the Swift wrapper holds the instance**. Swift must still release the VM when the screen goes away.
- Practical pattern: hold the VM in the wrapper, and in `deinit` cancel the bridge `Task`s and call `viewModel.clear()` — androidx `ViewModel` exposes `clear()` through its `ViewModelStore` machinery; calling it cancels `viewModelScope` and runs `onCleared()`. If you instead scope VMs through a `ViewModelStore` you own on the Swift side, clearing the store does the same. Either way the rule is the same as Option B's: *the wrapper's `deinit` must trigger cancellation*, or listeners leak.

```swift
deinit {
    tasks.forEach { $0.cancel() }
    viewModel.clear()   // cancels viewModelScope + runs onCleared()
}
```

### Option A notes
- `viewModelScope` uses `SupervisorJob() + Dispatchers.Main.immediate` on every platform — identical semantics to Android, no expect/actual.
- Never call `clear()` on app-scoped Koin singles (e.g. `MainViewModel`) — only screen-scoped VMs owned by a Swift wrapper.
- With shared Compose UI, pair with `koin-compose-viewmodel` (`koinViewModel()`) and Navigation 3's `rememberViewModelStoreNavEntryDecorator()` for per-entry scoping (see `templates/navigation.kt.md`).

---

## Option B — Legacy: custom BaseViewModel (expect/actual)

**When to use:** you must avoid an androidx dependency in shared code, or you are matching a pre-existing codebase built this way (the distilled source project uses this pattern).

### BaseViewModel (one-time setup, shared module)

**`shared/src/commonMain/kotlin/<pkg>/features/BaseViewModel.kt`**
```kotlin
expect open class BaseViewModel() : KoinComponent {
    val scope: CoroutineScope
    fun clear()
}
```

**`shared/src/androidMain/.../BaseViewModel.android.kt`**
```kotlin
actual open class BaseViewModel : ViewModel(), KoinComponent {
    actual val scope: CoroutineScope = viewModelScope

    // No-op: the Android lifecycle cancels viewModelScope via onCleared().
    actual fun clear() {}
}
```

**`shared/src/iosMain/.../BaseViewModel.ios.kt`**
```kotlin
actual open class BaseViewModel : KoinComponent {
    // SupervisorJob so one failing child coroutine doesn't cancel the whole
    // ViewModel scope (matches Android's viewModelScope semantics).
    actual val scope: CoroutineScope = CoroutineScope(SupervisorJob() + Dispatchers.Main)

    // Swift MUST call clear() when the hosting ObservableObject deinits,
    // otherwise the scope (and its Firestore listeners) leaks.
    actual fun clear() { scope.cancel() }
}
```

### ViewModel (Option B)

```kotlin
class <Feature>ViewModel(
    private val useCases: <Feature>UseCases,
) : BaseViewModel() {

    private val _uiState = MutableStateFlow<<Feature>State>(<Feature>State.Loading)
    val uiState: StateFlow<<Feature>State> = _uiState.asStateFlow()

    private val _events = Channel<String>(Channel.BUFFERED)
    val events = _events.receiveAsFlow()

    init { observe() }

    private fun observe() {
        scope.launch {
            useCases.observe()
                .catch { _uiState.value = <Feature>State.Error(it.message ?: "Unknown") }
                .collect { result ->
                    _uiState.value = when (result) {
                        is Result.Success -> <Feature>State.Loaded(result.data ?: emptyList())
                        is Result.Failure -> <Feature>State.Error(result.error?.message ?: "Unknown")
                    }
                }
        }
    }

    fun onEvent(event: <Feature>Event) {
        when (event) {
            <Feature>Event.Refresh -> observe()
            is <Feature>Event.Create -> create(event.input)
            is <Feature>Event.Delete -> delete(event.id)
            is <Feature>Event.ItemClicked -> {}
        }
    }

    private fun create(input: <Entity>Input) = scope.launch {
        when (val r = useCases.create(input)) {
            is Result.Success -> _events.send("Created")
            is Result.Failure -> _events.send(r.error?.message ?: "Error")
        }
    }

    private fun delete(id: String) = scope.launch {
        when (val r = useCases.delete(id)) {
            is Result.Success -> _events.send("Deleted")
            is Result.Failure -> _events.send(r.error?.message ?: "Error")
        }
    }
}
```

---

## State (both options)

```kotlin
sealed class <Feature>State {
    data object Loading : <Feature>State()
    data class Loaded(val items: List<<Entity>>) : <Feature>State()
    data class Error(val message: String) : <Feature>State()
}
```

## Event (both options)

```kotlin
sealed interface <Feature>Event {
    data object Refresh : <Feature>Event
    data class ItemClicked(val id: String) : <Feature>Event
    data class Create(val input: <Entity>Input) : <Feature>Event
    data class Delete(val id: String) : <Feature>Event
}
```

## UseCases Bundle (both options)

```kotlin
data class <Feature>UseCases(
    val observe: Observe<Entities>UseCase,
    val create: Create<Entity>UseCase,
    val delete: Delete<Entity>UseCase,
)
```
