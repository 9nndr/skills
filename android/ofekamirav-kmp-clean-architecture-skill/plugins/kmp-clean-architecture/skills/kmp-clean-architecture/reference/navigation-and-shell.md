# Navigation & App Shell — Concepts

Code lives in `templates/main-viewmodel.kt.md` (shell VM) and `templates/navigation.kt.md` (both platform UIs). This file explains *why* the pattern looks the way it does.

## Why one shell VM owns auth + sync + navigation gating

Auth state, sync lifecycle, and top-level routing are one problem, not three:

- **They share triggers.** A uid change simultaneously means "re-route", "restart syncs for the new user", and "re-check profile completeness". Splitting them across VMs (or duplicating them per platform) creates ordering bugs — e.g. Home mounts before syncs hydrate the DB.
- **They must agree across platforms.** Android Compose and SwiftUI both read the *same* `MainViewModel` (a Koin `single`), so a routing rule fixed once in Kotlin is fixed everywhere. Neither UI layer contains auth logic.
- **They outlive screens.** Sync jobs and the uid observer must survive every navigation; only an app-scoped single has the right lifetime. Feature VMs stay `factory`-scoped and disposable.

The shell exposes a tiny gating vocabulary: `uidState`, `isInitialCheckDone`, `isAppReady`, `isProfileIncomplete`, plus one-shots (`navigationEvent`, `loggedOutReason`). Everything else is private.

## App-ready gating flow

```
cold start
   │
   ▼
Splash / branded loader          (isInitialCheckDone = false, isAppReady = false)
   │
   ▼
observeUid() emits ──────────► uid == null ─────────────► Login
   │ uid != null
   ▼
validateSessionUseCase()
   ├─ INVALIDATED ─► sign-out + clear local ─► uid re-emits null ─► Login (+ LoggedOutReason)
   ├─ UNKNOWN (offline) ─► keep session, continue ┐
   └─ VALID ──────────────────────────────────────┤
                                                  ▼
                                    checkProfileAndStart()
                                    (local profile → else startSyncs(initialLoad)
                                     + poll until hydrated / timeout)
   ┌──────────────────────────────────────────────┤
   ▼                                              ▼
profile incomplete ─► CompleteRegister    profile complete ─► Home
                                          (isInitialCheckDone = true, isAppReady = true)
```

Both flags exist because they answer different questions: `isInitialCheckDone` = "has routing been decided at least once", `isAppReady` = "is critical data hydrated enough to render". The UI shows the loader whenever the *derived destination* is null, and pins the NavHost start destination to the first non-null destination — mounting navigation early is what causes one-frame Login flashes.

## Android vs iOS navigation philosophies

| | Android | iOS |
|---|---|---|
| Mechanism | Route strings + NavController (`Screen` sealed class, `createRoute(...)`) | State-driven: SwiftUI `switch onEnum(of: resolvedDestination)` + `NavigationPath` |
| Destination change | `LaunchedEffect` observes derived state, calls `navigate` | Recomposition — the switch simply renders the new destination |
| Screen args | Encoded in the route (path + query params) | Passed as Swift values through `AppRoute` enum cases |
| VM lifetime | `koinViewModel()` per back-stack entry | Wrapper `@State`/`@StateObject` objects, lazily built, nilled on sustained logout |

The iOS side is *declarative all the way down*: there is no imperative "navigate to Login" call — Login renders because `resolvedDestination` became `.login`. That's also why iOS needs care around **transient nil flickers**: during foreground revalidation the destination briefly resolves to nil; treating that as logout would destroy and rebuild every tab VM ("VM thrash"). Only `uid == nil && isInitialCheckDone` counts as a real logout.

## One-shot event semantics (replay = 1, DROP_OLDEST)

`navigationEvent` is a `MutableSharedFlow<AppNavigationEvent?>(replay = 1, extraBufferCapacity = 1, onBufferOverflow = DROP_OLDEST)`:

- **`replay = 1` — survives cold start.** A push-notification tap emits the event while the UI doesn't exist yet. When the NavHost / SwiftUI view finally subscribes, the replay cache delivers the pending deep link. A plain `SharedFlow(replay = 0)` or a Channel collected too late would drop it.
- **`DROP_OLDEST` — never suspends, never backs up.** If two notifications race, the user goes where they tapped last; stale deep links are worthless.
- **Consumed exactly once.** The consumer navigates, then calls `consumeNavigationEvent()`, which `tryEmit(null)` — overwriting the replay slot so re-subscribers (rotation, tab rebuild) don't replay a handled event. Collectors ignore `null`.

`loggedOutReason` uses the simpler StateFlow + `consume...()` reset pattern because it's read by exactly one screen (Login) and "None" is a meaningful idle state.

## Foreground revalidation

`onAppForeground()` (Android `MainActivity.onStart`, iOS `scenePhase == .active`) re-runs `validateSessionUseCase()` before restarting syncs. Rationale: a device resuming from days in background may belong to a deleted/disabled account; without revalidation it would happily serve stale cache. The check is offline-safe — only a *confirmed* `INVALIDATED` logs out; network failure (`UNKNOWN`) keeps the session, preserving offline-first behavior. Background transition calls `stopSyncs()` to detach remote listeners and save battery/reads.
