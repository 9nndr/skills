# Shell / Root MainViewModel Template

**Location:** `shared/src/commonMain/kotlin/<pkg>/features/main/MainViewModel.kt`

The shell VM owns auth state, session validation, sync lifecycle, and navigation gating for the whole app. Registered as a Koin **`single`** (never `factory`) — both platforms observe the same instance. See `reference/navigation-and-shell.md` for the reasoning.

## AppNavigationEvent (one-shot deep-link events)

**`shared/src/commonMain/kotlin/<pkg>/features/main/AppNavigationEvent.kt`**
```kotlin
sealed interface AppNavigationEvent {
    data object NavigateToHome : AppNavigationEvent
    data class NavigateToDetails(val itemId: String) : AppNavigationEvent
    data class NavigateToRequests(val subTabIndex: Int) : AppNavigationEvent
    data class NavigateToChat(
        val conversationId: String,
        val counterpartyName: String?,
        val counterpartyPhotoUrl: String?,
    ) : AppNavigationEvent
}
```

## Thin UseCases the shell depends on

```kotlin
class ValidateSessionUseCase(private val authRepository: AuthRepository) {
    /** Only confirmed-invalid users log out; network errors keep the session (offline-first). */
    suspend operator fun invoke(): AuthSessionStatus = authRepository.validateSession()
}

class StartSyncsUseCase(/* every syncing repository */) {
    suspend operator fun invoke() { /* repoA.startSync(); repoB.startSync(); ... */ }
    /** Wait (with timeout) only for repos critical to the Home screen. */
    suspend fun awaitCriticalSync(timeoutMs: Long = 8000L) {
        withTimeoutOrNull(timeoutMs) {
            combine(repoA.firstSyncComplete, repoB.firstSyncComplete) { a, b -> a && b }
                .first { it }
        }
    }
}

class StopSyncsUseCase(/* same repositories */) {
    suspend operator fun invoke() { /* repoA.stopSync(); ... — detach remote listeners */ }
}
```

Supporting domain types:
```kotlin
/** Result of validating the persisted session against the auth backend on app start. */
enum class AuthSessionStatus {
    VALID,        // token refresh succeeded
    INVALIDATED,  // account deleted/disabled/revoked — caller already signed out + cleared local data
    NO_SESSION,   // no user signed in
    UNKNOWN,      // network error — offline-first: keep user logged in
}

/** One-shot reason surfaced to the Login screen after an automatic logout. */
enum class LoggedOutReason { None, Invalidated }
```

## MainViewModel

```kotlin
class MainViewModel(
    private val sessionManager: SessionManager,
    private val validateSessionUseCase: ValidateSessionUseCase,
    private val startSyncsUseCase: StartSyncsUseCase,
    private val stopSyncsUseCase: StopSyncsUseCase,
    private val getUserProfileUseCase: GetUserProfileUseCase,
) : BaseViewModel() {   // or androidx ViewModel() if using viewmodel.kt.md Option A

    // ---- Exposed state (both platforms gate navigation on these) ----
    private val _uidState = MutableStateFlow<String?>(null)
    val uidState: StateFlow<String?> = _uidState.asStateFlow()

    private val _isInitialCheckDone = MutableStateFlow(false)
    val isInitialCheckDone: StateFlow<Boolean> = _isInitialCheckDone.asStateFlow()

    private val _isAppReady = MutableStateFlow(false)
    val isAppReady: StateFlow<Boolean> = _isAppReady.asStateFlow()

    private val _isProfileIncomplete = MutableStateFlow(false)
    val isProfileIncomplete: StateFlow<Boolean> = _isProfileIncomplete.asStateFlow()

    // One-shot reason the user was bounced to Login (e.g. account deleted server-side).
    // Login screen shows a message, then calls consumeLoggedOutReason().
    private val _loggedOutReason = MutableStateFlow(LoggedOutReason.None)
    val loggedOutReason: StateFlow<LoggedOutReason> = _loggedOutReason.asStateFlow()
    fun consumeLoggedOutReason() { _loggedOutReason.value = LoggedOutReason.None }

    // One-shot navigation events (push notification taps, deep links).
    // replay = 1 + DROP_OLDEST: survives cold start (UI subscribes late), never suspends emitter.
    private val _navigationEvent = MutableSharedFlow<AppNavigationEvent?>(
        replay = 1,
        extraBufferCapacity = 1,
        onBufferOverflow = BufferOverflow.DROP_OLDEST,
    )
    val navigationEvent: SharedFlow<AppNavigationEvent?> = _navigationEvent.asSharedFlow()
    fun consumeNavigationEvent() { _navigationEvent.tryEmit(null) }

    private var currentSyncJob: Job? = null
    private var checkProfileJob: Job? = null   // separate Job — cancel before re-running
    private var currentUid: String? = null

    init { observeAuthenticationState() }

    private fun observeAuthenticationState() {
        scope.launch {
            sessionManager.observeUid()
                .distinctUntilChanged()
                .catch { e -> platformLogger("MainViewModel", e.message ?: "error") }
                .collect { uid ->
                    try {
                        // Cancel any profile check still running for the previous uid.
                        checkProfileJob?.cancel(); checkProfileJob = null

                        // Flip loading flags BEFORE publishing uid to avoid a race
                        // where the UI routes on stale readiness.
                        _isAppReady.value = false
                        _isInitialCheckDone.value = false
                        currentUid = uid
                        _uidState.value = uid

                        if (uid != null) {
                            // Validate persisted session before trusting it.
                            when (validateSessionUseCase()) {
                                AuthSessionStatus.INVALIDATED -> {
                                    _loggedOutReason.value = LoggedOutReason.Invalidated
                                    // validateSession already signed out + cleared local data;
                                    // observeUid re-emits null and routing lands on Login.
                                    return@collect
                                }
                                // VALID proceeds; UNKNOWN keeps session (offline-first);
                                // NO_SESSION is defensive — let downstream reads decide.
                                else -> Unit
                            }
                            checkProfileJob = scope.launch { checkProfileAndStart() }
                        } else {
                            stopSyncs()
                            _isProfileIncomplete.value = false
                            _isInitialCheckDone.value = true
                            _isAppReady.value = true
                        }
                    } catch (ce: CancellationException) { throw ce }
                    catch (e: Exception) {
                        // A failing emission must not kill the whole observation.
                        _isInitialCheckDone.value = true
                        _isAppReady.value = true
                    }
                }
        }
    }

    /** Profile completeness gate: local first, then start syncs and poll until hydrated. */
    private suspend fun checkProfileAndStart() {
        var user: User? = (getUserProfileUseCase().firstOrNull() as? Result.Success)?.data

        if (user == null) {
            if (currentSyncJob?.isActive != true) startSyncs(initialLoad = true)
            var attempts = 0
            while (user == null && attempts < 20) {
                delay(200)
                user = (getUserProfileUseCase().firstOrNull() as? Result.Success)?.data
                attempts++
            }
        }

        _isProfileIncomplete.value = user == null || !isProfileComplete(user)
        _isInitialCheckDone.value = true
        _isAppReady.value = true
        if (user != null && currentSyncJob?.isActive != true) startSyncs(initialLoad = false)
    }

    // Gate Home ONLY on hard requirements (e.g. legal consent). Optional profile
    // fields must never block routing (App Review rejection risk: onboarding loop).
    private fun isProfileComplete(profile: User): Boolean = profile.agreedToTerms

    /**
     * Platform lifecycle hook — call on every return to foreground
     * (Android MainActivity.onStart / iOS scenePhase == .active).
     * Re-validates the session so a resumed device detects a server-side
     * account deletion instead of serving stale cache. Offline-safe.
     */
    fun onAppForeground() {
        scope.launch {
            if (currentUid != null && validateSessionUseCase() == AuthSessionStatus.INVALIDATED) {
                _loggedOutReason.value = LoggedOutReason.Invalidated
                return@launch
            }
            startSyncs(initialLoad = false)
        }
    }

    fun startSyncs(initialLoad: Boolean = false) {
        if (currentUid == null || (currentSyncJob?.isActive == true && !initialLoad)) return
        if (initialLoad) { _isInitialCheckDone.value = false; _isAppReady.value = false }
        currentSyncJob = scope.launch {
            try {
                startSyncsUseCase()
                if (initialLoad) {
                    startSyncsUseCase.awaitCriticalSync(timeoutMs = 8000)
                }
            } finally {
                if (initialLoad) { _isInitialCheckDone.value = true; _isAppReady.value = true }
            }
        }
    }

    fun stopSyncs() {
        currentSyncJob?.cancel(); currentSyncJob = null
        scope.launch { stopSyncsUseCase() }   // detach remote listeners
    }

    // Deep-link entry: platform notification handler maps payload → event.
    fun emitNavigationEvent(event: AppNavigationEvent) {
        scope.launch { _navigationEvent.emit(event) }
    }
}
```

## Notes

- **Koin `single`**, injected via `koinInject()` on Android and a `fun mainViewModel(): MainViewModel = KoinPlatform.getKoin().get()` helper on iOS. One instance per process — iOS wrappers must never call `clear()` on it.
- **`checkProfileJob` cancellation is mandatory.** Every new uid emission (or a manual re-check like a `signalProfileComplete()` hook) cancels the previous job first; otherwise two concurrent checks race on the readiness flags.
- **Set loading flags before `_uidState.value = uid`.** Consumers combine both; publishing uid first lets the UI route with stale `isAppReady = true`.
- **`navigationEvent` protocol:** UI collects → navigates → calls `consumeNavigationEvent()`, which emits `null` into the replay cache so re-subscribers don't replay a consumed event. Consumers must ignore `null`. See `templates/navigation.kt.md` for both platform consumers.
- **`awaitCriticalSync` with timeout** — wait only for repos the Home screen needs; on timeout proceed anyway and show whatever data exists.
- **Never gate Home on optional profile fields.** Only hard requirements (legal consent) may keep `isProfileIncomplete = true`.
