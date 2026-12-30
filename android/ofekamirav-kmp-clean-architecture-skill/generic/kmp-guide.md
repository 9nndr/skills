
# KMP Clean Architecture Skill

Reusable scaffold for Kotlin Multiplatform apps: Clean Architecture (domain/data/features), Koin DI, Ktor, SqlDelight or Room-KMP, optional Firebase via gitlive SDK, SKIE for iOS interop. Battle-tested patterns.

## STEP 0 — Ask Direction (MANDATORY)

Before generating ANY file, ask the developer:

**Q1 — Data strategy?**
1. **Offline-first** — local DB is source of truth; background sync; optimistic writes with `sync_state`. Best for: apps usable without network, mobile-heavy UX.
2. **Online-first / cloud-driven** — remote is source of truth; minimal cache. Best for: real-time collab, strong consistency.
3. **Hybrid (cache + remote)** — local cache with TTL, remote authoritative on conflict. Best for: read-heavy with occasional writes.
4. **Remote-only** — no persistence. Best for: ephemeral data, search, admin tooling.

**Q2 — Local DB?**
- **SqlDelight** — mature, type-safe SQL. Default.
- **Room-KMP** — verify stable status vs current AndroidX Room release notes before choosing.
- **None** — remote-only chose above.

**Q3 — iOS interop?**
- **SKIE** — recommended. Auto-bridges Flow / sealed / suspend to Swift.
- **Plain framework** — manual bridging.
- (JetBrains **Swift Export** is still experimental as of mid-2026 — no Flow support, mutually exclusive with SKIE's Obj-C export. Not for production yet; see `reference/tech-stack.md`.)

**Q3b — ViewModel base?**
1. **androidx `lifecycle-viewmodel` in commonMain** — modern, Google-official. Real `viewModelScope` on all platforms, no manual scope. Recommended for new projects.
2. **Custom `BaseViewModel` expect/actual** — legacy. Choose when avoiding androidx deps in shared code or matching an existing codebase.

Both documented in `templates/viewmodel.kt.md` (Option A / Option B).

**Q4 — Backend?**
- **Firebase gitlive** (Auth/Firestore/Functions/Storage/Messaging/Config)
- **REST via Ktor** (own backend)
- **Both**
- **None**

**Q4b — Backend depth?** (if Q4 includes Firebase)
1. **SDK only** — Auth/Firestore direct from client, no custom Functions.
2. **Functions as secret proxy** — thin callables hiding third-party API keys (LLM, Places, image CDN — any provider that bills per key).
3. **Full backend** — callables with validation/orchestration + webhooks (multi-party writes, money flows — the skill scaffolds the Functions infra; domain-specific orchestration is up to you).

Also ask: **any of media upload / AI features / place search (addresses, venues)?** Media upload and AI each gate a `templates/backend/*` file; place search gates `templates/places.kt.md` (Places key server-side only).

**Q5 — UI stack?**
- **Compose Multiplatform** (Android + iOS shared UI) — pair with **Navigation 3** (modern; `templates/navigation.kt.md`)
- **Compose (Android) + SwiftUI (iOS)** with shared VMs via SKIE — pair with sealed `Screen` + state-driven SwiftUI switch

**Session storage?** (asked with Q2)
1. **DataStore KMP, single common impl** — modern, one `SessionManagerImpl` in commonMain. Recommended.
2. **Per-platform impls** (DataStore / NSUserDefaults) — legacy; choose for NSUserDefaults interop (App Groups, existing native code).

Both in `templates/session-manager.kt.md` (Variant A / Variant B).

Branch templates on answers:
- Offline-first → `templates/repository/offline-first.kt.md` + `templates/sqldelight.kt.md`
- Online-first → `templates/repository/online-first.kt.md`
- Hybrid → `templates/repository/hybrid.kt.md`
- Remote-only → `templates/repository/remote-only.kt.md` (skip DAO/DB)
- Q4b = 2 or 3 → `templates/backend/firebase-functions.md` + `templates/backend/callable-client.kt.md`
- Media upload → `templates/backend/image-upload.md`
- AI features → `templates/backend/ai-proxy.md`
- Place search → `templates/places.kt.md`

## Navigation

| Need | File |
|------|------|
| Architecture layers & rules | `reference/architecture.md` |
| Folder layout | `reference/module-structure.md` |
| Tech stack + version-check policy | `reference/tech-stack.md` |
| Navigation & shell pattern | `reference/navigation-and-shell.md` |
| Parallel subagent scaffolding | `reference/parallel-agents.md` |
| UseCase | `templates/usecase.kt.md` |
| Repository (per strategy) | `templates/repository/<strategy>.kt.md` |
| Feature ViewModel + State + Event | `templates/viewmodel.kt.md` |
| Shell/root MainViewModel | `templates/main-viewmodel.kt.md` |
| Navigation (Android + iOS bridge) | `templates/navigation.kt.md` |
| SessionManager | `templates/session-manager.kt.md` |
| Error handling (production-grade) | `templates/error-handling.kt.md` |
| Koin AppModule | `templates/koin-module.kt.md` |
| SqlDelight `.sq` + DatabaseDriverFactory | `templates/sqldelight.kt.md` |
| Firestore RemoteDataSource (gitlive `.snapshots()`) | `templates/remote-datasource.kt.md` |
| Standalone sync manager (offline-first) | `templates/sync-manager.kt.md` |
| External API client (direct Ktor vs Functions proxy) | `templates/api-client.kt.md` |
| Firebase Cloud Functions backend scaffold | `templates/backend/firebase-functions.md` |
| Callable client (KMP side) | `templates/backend/callable-client.kt.md` |
| Image upload (signed CDN) | `templates/backend/image-upload.md` |
| AI/LLM proxy + local prediction cache + RAG | `templates/backend/ai-proxy.md` |
| Google Places (autocomplete/details via Callable proxy) | `templates/places.kt.md` |
| Compose Screen binding | `templates/screen.kt.md` |
| Android release build (R8, Play optimization) | `templates/release-config.md` |
| Feature spec (versioned, GIVEN/WHEN/THEN) | `templates/feature-spec.md` |
| New KMP project | `checklists/new-project.md` |
| Add feature end-to-end | `checklists/new-feature.md` |
| Modify existing feature (spec-first) | `checklists/modify-feature.md` |

## Parallel Execution (optional)

When scaffolding a full feature (`checklists/new-feature.md`) **and the harness supports spawning subagents** — Claude Code (Task/Agent tool + plugin lane agents), Cursor 2.4+ (native subagents), Antigravity (programmatic subagents): follow `reference/parallel-agents.md` — spec + domain + `.sq` serial first, then fan out data / features / presentation / tests lanes to concurrent agents (`agents/kmp-*.md` files are the lane prompts), then merge Koin wiring + navigation + build serially. Harness without subagents (Copilot CLI, plain Codex): same phases, sequential — the file still applies as an ordering contract. Skip parallelization for small features (≤ ~4 files) and for `modify-feature` flows.

## Out of Scope

This skill deliberately does NOT cover the following — do not improvise generic patterns for them; tell the developer they are out of scope and point at the official docs instead:

- **Google Maps UI** (map views, markers, camera, clustering) — platform UI concern; only Places autocomplete/details data flow is covered (`templates/places.kt.md`).
- **RevenueCat / in-app purchases & subscriptions.**
- **Push-notification UI/deep-link routing beyond the shell VM hook** — FCM token plumbing is referenced, vendor campaign tooling is not.
- **Analytics/attribution SDKs** (Amplitude, AppsFlyer, …).
- **CI/CD pipelines beyond the version-check workflow.**

## Core Rules

1. **Domain pure** — no Android/iOS/Firebase/Ktor imports in `domain/`. Only Kotlin stdlib + coroutines + own models.
2. **Repository interface in domain, impl in data**.
3. **UseCase is single-method** — `operator fun invoke(...)`. Thin wrapper.
4. **ViewModel base per Q3b**: modern = `androidx.lifecycle.ViewModel` in commonMain (`viewModelScope` everywhere); legacy = `BaseViewModel` expect/actual (`viewModelScope` on Android, manual scope + `clear()` on iOS). See `templates/viewmodel.kt.md`.
5. **Shell VM (`MainViewModel`)** owns auth state, session validation, sync lifecycle, app-ready gating, deep-link nav events. Feature VMs never touch these directly.
6. **State = sealed class**, **Event = sealed interface**, **UseCases = data class bundle** (feature-specific).
7. **DI**: `single` for repos/usecases/DAOs/DB, `factory` for feature ViewModels. `single` for MainViewModel. `expect val platformModule`.
8. **`Result<out R, out E>`** (with `E : Error` bound on `Failure`) — sealed interface + `Error` interface (`message` + optional `debugInfo`). Global `ErrorParser` (Throwable → `ParsedError`) + per-domain `<Feature>ErrorMapper` (ParsedError + Operation enum → user message).
9. **DTO ↔ Domain via extension functions** (`.toDomain()`, `.toDto()`).
10. **Session state via `SessionManager`** (interface + platform impls). Never bypass to raw prefs/keychain.
11. **Navigation:** Compose+SwiftUI split = NavHost + sealed `Screen` (Android) / state-driven SwiftUI switch via SKIE (iOS). Compose Multiplatform shared UI = Navigation 3 (backstack-as-state). Both in `templates/navigation.kt.md`.
12. **No hardcoded secrets** — BuildKonfig from `local.properties` for non-secret config only. Third-party API keys (LLM, Places, CDN…) NEVER ship in the client — proxy via Cloud Functions (`templates/api-client.kt.md`).
12b. **Money / cross-user invariant writes go through a Callable**, never direct Firestore from client. Reads may subscribe to Firestore directly.
13. **No hardcoded library versions** — `<<VERIFY_LATEST>>` + verify via `reference/tech-stack.md` sources.
14. **Always re-throw `CancellationException`** in catch blocks. Never swallow.
15. **Every feature has a versioned `spec.md`** at `.claude/docs/<feature>/spec.md` (`templates/feature-spec.md`); modifications go through `checklists/modify-feature.md` (spec update + version bump + changelog in the same commit), never hand-edited.

## Version Resilience Protocol

Before any `build.gradle.kts` / dependency snippet:

1. **Every version token** = `<<VERIFY_LATEST>>` until verified against source in `reference/tech-stack.md`.
2. **Use `libs.versions.toml`** always. Never inline.
3. **Prefer BOMs** — Firebase BOM, Compose BOM, Ktor BOM.
4. **Confirm KMP-compat** — check Maven Central for `-iosArm64` variant OR restrict to `androidMain`. `scripts/check-versions.sh` automates this: stable-only whitelist (no alpha/beta/rc/eap) + per-artifact iOS-target verification against the official repos (Maven Central / Google Maven).
5. **Prefix generated snippets** with `// Verified <YYYY-MM-DD> via <source-url>`.
6. **Quarterly self-check** — `scripts/check-versions.sh` + GitHub Action.
7. **Cross-version compatibility** — latest-of-each is not enough; verify the pairs Kotlin↔CMP, Kotlin↔SKIE, Kotlin↔KSP↔Room, AGP↔Gradle against the official matrices in `reference/tech-stack.md` (Compatibility Matrix section). Kotlin is chosen first (newest supported by both CMP and SKIE); everything else follows.

## Self-Maintenance

- `scripts/check-versions.sh` — Maven Central query, latest stable of every listed dep.
- `.github/workflows/version-check.yml` — quarterly automated run, opens issue on drift.
- On major-version bump (Kotlin 2→3, Ktor 3→4, Compose 1.x→2.x): update `reference/tech-stack.md` review date + regenerate affected template snippets.

## Red Flags — STOP

- Firebase import in `domain/` → move to `data/`
- Business logic in `@Composable` → move to UseCase
- DAO injected into feature ViewModel → route via Repository
- `try/catch` in domain layer → return `Result.Failure`
- Skipping `expect/actual` for platform code → abstract it
- Feature VM registered as `single` → change to `factory`
- Hardcoded non-secret config → BuildKonfig; third-party API secret anywhere in client → Functions proxy
- Version literal in template → `<<VERIFY_LATEST>>`
- Feature VM directly calling `SessionManager.setUid()` → route via auth use case
- Navigation logic inside a screen → hoist to shell VM or dedicated nav controller
- Swallowing `CancellationException` in catch → re-throw
- Raw `Throwable.message` shown to user → ErrorParser + `<Feature>ErrorMapper`
- `DebugErrorInfo` rendered in UI → logs only
- `upsertSyncedOnly` overwriting `PENDING_*` rows → skip pending (data-loss bug)
- Background sync/write launched in `viewModelScope` → use injected `applicationScope`
- iOS ViewModel without `clear()` on disappear (legacy BaseViewModel only) → scope leak
- Raw DTO leaking into `features/` layer → map to domain in data layer
- Client writing money/privileged state to Firestore → route via Callable/webhook on the backend
- Release build without R8 (`isMinifyEnabled = false` or blanket `-keep class ** { *; }`) → Play Console flags "App optimization: Low"; apply `templates/release-config.md`

## Reference Documents

### architecture

# KMP Clean Architecture Reference

## Layer Diagram

```
┌──────────────────────────────────────────────────┐
│ PRESENTATION (per-platform)                       │
│  composeApp/ (Android Compose) + iosApp/ (SwiftUI)│
│  Screens, navigation, theme                       │
└──────────────────────────────────────────────────┘
                       ↓ binds koinViewModel()
┌──────────────────────────────────────────────────┐
│ FEATURES (shared/commonMain/features/<feat>/)    │
│  ViewModel + State + Event + UseCases bundle     │
│  Shell VM: features/main/MainViewModel.kt        │
└──────────────────────────────────────────────────┘
                       ↓ calls
┌──────────────────────────────────────────────────┐
│ DOMAIN (shared/commonMain/domain/)               │
│  model/ + repository/ (interfaces) + usecase/    │
│  PURE Kotlin — no platform/framework deps        │
└──────────────────────────────────────────────────┘
                       ↑ implements
┌──────────────────────────────────────────────────┐
│ DATA (shared/commonMain/data/)                   │
│  repository/ (impls) + local/ (DAO+DB) +         │
│  remote/ (DataSource+API+DTO) + session/ + sync/ │
└──────────────────────────────────────────────────┘
```

## Layer Rules

### Domain
- Pure Kotlin + kotlinx (coroutines, datetime, serialization).
- No Firebase, Ktor, Android, iOS, SqlDelight imports.
- `domain/model/` — data classes, enums, value objects.
- `domain/repository/` — interfaces only.
- `domain/usecase/` — one class per use case. `operator fun invoke(...): Result<T, Error>`.

### Data
- Implements domain repository interfaces.
- `data/local/` — DAO classes wrapping SqlDelight queries or Room DAOs. `DatabaseDriverFactory` expect/actual.
- `data/remote/datasource/<feat>/` — interface + Service impl (Firestore/Ktor).
- `data/remote/dto/` — `@Serializable` DTOs + `.toDomain()` / `.toDto()` extensions.
- `data/remote/api/` — typed API clients (Ktor) for external REST.
- `data/repository/<X>RepositoryImpl.kt` — orchestrates local + remote per chosen strategy.
- `data/session/` — auth/session state.
- `data/sync/` — background sync managers (offline-first only).

### Features
- One folder per feature: `features/<feat>/`.
- ViewModel: extends androidx `ViewModel` in commonMain (modern) or `BaseViewModel` expect/actual (legacy) — see `templates/viewmodel.kt.md`.
- State: `sealed class XState { data object Loading; data class Loaded(...); data class Error(msg) }`.
- Event: `sealed interface XEvent { ... }`.
- UseCases bundle: `data class XUseCases(val a: AUseCase, val b: BUseCase, ...)`.
- Shell VM in `features/main/MainViewModel.kt` — owns cross-cutting state.

### Presentation
- Android: Compose in `composeApp/src/androidMain/`.
- iOS: SwiftUI in `iosApp/`, calls shared VMs via SKIE-generated bridges.
- Screens use `koinViewModel()` (Compose) / manual init (iOS).
- `when(uiState)` over sealed State; `viewModel::onEvent` for user actions.

## Data Strategy Patterns

### Offline-First
- Local DB = source of truth.
- Writes: optimistic. Insert row with `sync_state = PENDING_CREATE` + `pending_op_id`. UI sees row immediately. Background job calls remote → on success `markSynced`, on failure `rollback` + emit error via `SyncErrorBus`.
- Reads: `Flow<List<T>>` from DAO. Background `startXSync()` subscribes to remote snapshots and writes to local DB.
- Use when: app must work offline, conflict tolerance ok.

### Online-First
- Remote = source of truth.
- Writes: call remote first. On success, optionally cache locally.
- Reads: subscribe to remote `Flow` (Firestore `.snapshots()` or polling).
- Use when: real-time collab, strong consistency, network usually available.

### Hybrid
- Cache locally with TTL or version stamp.
- Reads: emit cached → fetch remote → upsert cache → emit fresh.
- Writes: write-through (remote first, then cache).

### Remote-Only
- No local DB. Every call hits network.

## Sync State Enum (offline-first)

```kotlin
enum class SyncState { SYNCED, PENDING_CREATE, PENDING_UPDATE, PENDING_DELETE, FAILED }
```

Add `sync_state TEXT NOT NULL DEFAULT 'SYNCED'`, `pending_op_id TEXT`, `pending_error TEXT` columns to every synced table.

## Result + Error

Canonical definitions live in `templates/error-handling.kt.md` — do not redefine here. Contract: `Result<out R, out E>` sealed interface (`Success` / `Failure<E : Error>`), `Error` interface with `message` + optional `debugInfo`, global `ErrorParser` (Throwable → `ParsedError`), per-domain `<Feature>ErrorMapper` (ParsedError + Operation enum → user-facing error).
### module-structure

# Canonical Module Structure

Three modules + an optional backend at repo root. Package placeholder: `org.example.app`.

```
<repo>/
├── shared/          # KMP module — ALL business logic
├── composeApp/      # Android app (Jetpack Compose)
├── iosApp/          # iOS app (SwiftUI, Xcode project)
└── functions/       # Firebase Functions backend (TypeScript) — server-side logic,
                     # provider webhooks, privileged Firestore writes
```

## shared/src/commonMain/kotlin/org/example/app/

```
domain/                          # PURE Kotlin — no platform/framework imports
├── model/                       # entities, enums, value objects (one subdir per domain area)
├── repository/                  # repository INTERFACES only
└── usecase/                     # one class per use case, grouped by feature
    ├── auth/                    #   ValidateSessionUseCase, login/logout
    ├── main/                    #   StartSyncsUseCase, StopSyncsUseCase (shell VM deps)
    └── <feature>/               #   feature-specific use cases

data/                            # implements domain; owns all IO
├── local/
│   └── dao/                     # SqlDelight DAOs wrapping generated queries
├── remote/
│   ├── dto/                     # wire models (kotlinx.serialization) + mappers to domain
│   ├── datasource/              # per-entity remote data sources (Firestore/Ktor calls)
│   ├── api/                     # external third-party API clients (AI, Places, CDN)
│   └── error/                   # ErrorParser, ParsedError (see templates/error-handling.kt.md)
├── repository/                  # <Entity>RepositoryImpl — offline-first/online-first/hybrid
├── session/                     # SessionManager interface (templates/session-manager.kt.md)
└── sync/                        # sync engine helpers: SyncErrorBus, pending-op processing

features/                        # presentation logic, still shared
├── BaseViewModel.kt             # legacy Option B only; modern Option A uses androidx ViewModel directly
├── main/                        # SHELL: MainViewModel, AppDestination, AppNavigationEvent
└── <feature>/                   # <Feature>ViewModel + State + Event + UseCases bundle
    └── <subflow>/               # nested flows (e.g. register/email_verification)

di/                              # AppModule.kt: initKoin(), commonModule, expect platformModule
utils/
├── extensions/                  # mappers (DTO/entity → domain), platformLogger expect
│   └── errorMappers/            # <Domain>ErrorMapper — per-feature error → user message
├── converters/                  # display/unit converters
└── helpers/                     # misc pure helpers
```

## shared/src/commonMain/sqldelight/

```
sqldelight/
├── org/example/app/             # one .sq file per table (userProfile.sq, <entity>.sq, ...)
└── migrations/                  # 1.sqm, 2.sqm, ... — numbered schema migrations
```

## shared/src/androidMain/kotlin/org/example/app/

```
Platform.android.kt              # actual Platform info
data/local/dao/DatabaseDriverFactory.android.kt   # AndroidSqliteDriver
data/session/SessionManager.kt   # PlatformSessionManager (Jetpack DataStore)
di/AppModule.android.kt          # actual platformModule (OkHttp engine, driver, session)
features/BaseViewModel.android.kt # actual: ViewModel() + viewModelScope
utils/
├── extensions/logger.android.kt # actual platformLogger (Log.d)
├── LocationProvider.android.kt / NetworkMonitor.android.kt / IdGenerator.android.kt
└── ...                          # other actuals needing Context/Play Services
```

## shared/src/iosMain/kotlin/org/example/app/

```
Platform.ios.kt
data/local/dao/DatabaseDriverFactory.ios.kt       # NativeSqliteDriver
data/session/SessionManager.kt   # PlatformSessionManager (NSUserDefaults + StateFlow)
di/AppModule.ios.kt              # actual platformModule (Darwin engine, driver, session)
di/Koin.kt                       # Swift entry points: doInitKoin(), mainViewModel(), per-VM getters
features/BaseViewModel.ios.kt    # actual: CoroutineScope(SupervisorJob() + Dispatchers.Main)
utils/                           # iOS actuals (logger via NSLog, CoreLocation provider, ...)
```

## composeApp/src/androidMain/kotlin/org/example/app/

```
MainActivity.kt                  # setContent { AppNavigation() }; onStart → mainViewModel.onAppForeground()
MyApplication.kt                 # initKoin { androidContext(...) }
presentation/
├── navigation/                  # Screen.kt, AppNavigation.kt, BottomNavItem, NavExtensions
├── screens/<feature>/           # Composable screens binding koinViewModel()
├── components|widgets/          # shared composables (toasts, loaders)
└── theme/                       # colors, typography
```

## iosApp/iosApp/

```
iOSApp.swift                     # @main: doInitKoin(); scenePhase → willEnterForeground/Background
Navigation/                      # AppNavigationView.swift (state-driven switch), AppRoute.swift
Screens/
├── Main/MainViewModelWrapper.swift   # @MainActor ObservableObject bridging shell VM (SKIE)
└── <Feature>/                   # SwiftUI screens + <Feature>ViewModelWrapper per feature
Components/  Theme/  Helpers/  Utils/  # shared SwiftUI pieces, colors, formatters
```

## Where new code goes

| You are adding... | Put it in |
|---|---|
| A new entity + CRUD | `domain/model` + `domain/repository` + `data/repository` + `data/local/dao` + `.sq` file |
| A screen with logic | `features/<feature>/` (VM/State/Event) + platform screen in composeApp & iosApp |
| A third-party REST API client | `data/remote/api/` (Ktor), DTOs in `data/remote/dto/` |
| Privileged/server-side logic | `functions/src/` (Firebase Functions at repo root) — client calls it via `FirebaseFunctions` or Ktor |
| A platform capability (GPS, biometrics) | interface in commonMain `utils/` or `domain/`, actuals/impls in androidMain + iosMain, bound in `platformModule` |
| A new Koin binding | `di/AppModule.kt` (common) or `AppModule.<platform>.kt` |

## Notes

- **Dependency direction:** features → domain ← data. `domain/` never imports from `data/`, `features/`, or any SDK. See `reference/architecture.md`.
- **Platform impls mirror commonMain paths** (`data/session/SessionManager.kt` exists in all three source sets) — same package, so DI modules swap implementations without expect/actual ceremony.
- **`di/Koin.kt` (iosMain) is the Swift surface:** every VM Swift needs gets a top-level getter there; SKIE + the shared framework export them as `KoinKt.mainViewModel()` etc.
- **`functions/` is a sibling of the mobile code, not part of `shared/`** — deploy independently; the KMP client only knows callable names and DTO shapes (`data/remote/datasource`).
- Keep `.sq` files under the same package path as the Kotlin code so generated queries land in `org.example.app`.

### navigation-and-shell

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

### parallel-agents

# Parallel Agent Execution (optional)

Speed up `checklists/new-feature.md` by fanning independent layers out to concurrent subagents. **Only when the harness supports spawning subagents**:

- **Claude Code** — Task/Agent tool; plugin installs ship ready lane agents (`agents/kmp-*.md`).
- **Cursor 2.4+** — native subagents (parallel child agents with their own context). Spawn one generic subagent per lane and paste the matching `agents/kmp-*.md` body + the prompt recipe below as its task prompt.
- **Antigravity** — the main agent can spawn subagents programmatically; same lane-prompt approach as Cursor.
- **No subagents** (Copilot CLI, plain Codex, older versions of the above): execute the same phases sequentially in the order below; everything else in this file still applies as an ordering contract.

Capability check beats tool-name check: if you can spawn parallel child agents with isolated context, fan out; if not, go sequential. Never guess — a hallucinated fan-out that runs in one context produces interleaved half-files.

## Why this is safe

Clean Architecture makes the fan-out legal: once `domain/` (models, repository interfaces, use cases) and the `.sq` schema exist, the data / features / presentation layers depend only on those contracts — never on each other. Each parallel agent owns a disjoint set of files.

## Phase plan

```
Phase A — SERIAL (orchestrator itself, never delegated):
  1. spec.md            (.claude/docs/<feat>/spec.md — developer approves)
  2. domain/            (models + <Feature>Error + repository interface + use cases)
  3. sqldelight/<pkg>/<entity>.sq   (offline-first/hybrid only)
  4. Gradle build once  → SqlDelight codegen exists before Phase B compiles against it

Phase B — PARALLEL (one agent per lane, disjoint file sets):
  Agent "data"          → data/local/dao/, data/remote/dto/, data/remote/datasource/<feat>/,
                          data/repository/<Entity>RepositoryImpl.kt,
                          utils/errorMappers/<Feature>ErrorMapper.kt
  Agent "features"      → features/<feat>/ (State, Event, UseCases bundle, ViewModel)
  Agent "presentation"  → composeApp Screen, iOS SwiftUI wrapper, navigation route registration
  Agent "tests"         → unit tests for use cases (mock repository) + ErrorMapper tests

Phase C — SERIAL (orchestrator, after ALL Phase B agents return):
  1. Koin wiring        (single merge point — see "Shared files" below)
  2. Build Android + iOS
  3. Fix cross-lane mismatches (orchestrator, not re-spawned agents)
  4. Run Phase 6 verification from checklists/new-feature.md
```

## Shared files — the hard rule

Two agents must NEVER write the same file. Files with multiple touchpoints are **orchestrator-only, Phase C**:

| File | Why |
|---|---|
| Koin `AppModule` / `commonModule` | Every lane produces registrations — orchestrator merges them |
| Navigation graph / `Screen` sealed class | Presentation lane may PROPOSE the route; orchestrator applies it if other features' routes live in the same file |
| `libs.versions.toml`, `build.gradle.kts` | Version Resilience Protocol — orchestrator only |
| `spec.md` | Written in Phase A, read-only afterwards |

Each Phase B prompt must state: "Do NOT touch DI modules, navigation graphs, or Gradle files. Output needed registrations as a comment block at the end of your report."

## What each Phase B agent must receive in its prompt

Subagents share no conversation context. Pass explicitly:

1. The approved `spec.md` content (or path).
2. The **full text of the domain contracts** it codes against (repository interface, models, error type) — not just paths.
3. The STEP 0 answers (data strategy, DB, ViewModel base, backend, UI stack).
4. Paths of the exact skill templates for its lane (e.g. data lane: `templates/repository/offline-first.kt.md`, `templates/remote-datasource.kt.md`, `templates/error-handling.kt.md`).
5. The package name and existing code conventions (point at one existing feature as reference if the project has one).
6. The shared-files prohibition above.

## Failure handling

- An agent returns broken/nonconforming code → orchestrator fixes it in Phase C or re-runs that one lane; never re-runs the whole fan-out.
- Compile errors in Phase C are usually cross-lane naming drift (DTO field vs `.sq` column, event name vs screen callback). Orchestrator resolves against `spec.md` as the source of truth.
- If two lanes both needed a helper that doesn't exist (e.g. a formatter in `utils/`), orchestrator creates it once in Phase C and rewires.

## When NOT to parallelize

- Feature touches ≤ ~4 files (small remote-only feature) — spawn overhead exceeds the win; go sequential.
- Modify-feature flow (`checklists/modify-feature.md`) — diffs are cross-layer and entangled; sequential.
- New-project scaffold — mostly serial by nature (Gradle → codegen → everything); only the per-feature slices inside it parallelize.

## Claude Code plugin agents

When installed as a Claude Code plugin, this skill ships lane agents (`agents/kmp-data-layer.md`, `agents/kmp-feature-layer.md`, `agents/kmp-presentation-layer.md`, `agents/kmp-test-writer.md`). Prefer spawning those (they carry the lane rules already); fall back to general-purpose subagents with the prompt recipe above otherwise. The user sees each agent as a live task row in the Claude Code UI while they run concurrently.

### tech-stack

# Canonical Tech Stack

Single source of truth for coordinates and where to verify versions. **Every version below is `<<VERIFY_LATEST>>` by design** — resolve it against the listed source at generation time, never from memory.

<!-- Review date: <<STAMP_ON_VERIFY>> — update whenever versions are re-verified -->

| Library | Coordinate (group:artifact) | Version | Source of truth for latest |
| --- | --- | --- | --- |
| Kotlin (+ KMP plugin) | `org.jetbrains.kotlin.multiplatform` (plugin) | `<<VERIFY_LATEST>>` | https://github.com/JetBrains/kotlin/releases |
| kotlinx-coroutines | `org.jetbrains.kotlinx:kotlinx-coroutines-core` | `<<VERIFY_LATEST>>` | https://central.sonatype.com/artifact/org.jetbrains.kotlinx/kotlinx-coroutines-core |
| kotlinx-serialization | `org.jetbrains.kotlinx:kotlinx-serialization-json` (+ plugin `org.jetbrains.kotlin.plugin.serialization`, same version as Kotlin) | `<<VERIFY_LATEST>>` | https://github.com/Kotlin/kotlinx.serialization/releases |
| kotlinx-datetime | `org.jetbrains.kotlinx:kotlinx-datetime` | `<<VERIFY_LATEST>>` | https://github.com/Kotlin/kotlinx-datetime/releases |
| Ktor client | `io.ktor:ktor-client-core`, `-content-negotiation`, `-logging`, `io.ktor:ktor-serialization-kotlinx-json`; engines `io.ktor:ktor-client-okhttp` (android), `io.ktor:ktor-client-darwin` (ios) | `<<VERIFY_LATEST>>` | https://github.com/ktorio/ktor/releases |
| Koin | `io.insert-koin:koin-core`, `koin-android`, `koin-androidx-compose`, `koin-compose`, `koin-compose-viewmodel`, `koin-test` | `<<VERIFY_LATEST>>` | https://github.com/InsertKoinIO/koin/releases |
| SqlDelight | `app.cash.sqldelight:runtime`, `coroutines-extensions`, `android-driver`, `native-driver`; plugin `app.cash.sqldelight` | `<<VERIFY_LATEST>>` | https://github.com/sqldelight/sqldelight/releases |
| gitlive firebase-auth | `dev.gitlive:firebase-auth` | `<<VERIFY_LATEST>>` | https://github.com/GitLiveApp/firebase-kotlin-sdk/releases |
| gitlive firebase-firestore | `dev.gitlive:firebase-firestore` | `<<VERIFY_LATEST>>` | (same — keep ALL gitlive artifacts on ONE version) |
| gitlive firebase-functions | `dev.gitlive:firebase-functions` | `<<VERIFY_LATEST>>` | (same) |
| gitlive firebase-storage | `dev.gitlive:firebase-storage` | `<<VERIFY_LATEST>>` | (same) |
| gitlive firebase-messaging | `dev.gitlive:firebase-messaging` | `<<VERIFY_LATEST>>` | (same) |
| gitlive firebase-config | `dev.gitlive:firebase-config` | `<<VERIFY_LATEST>>` | (same) |
| gitlive firebase-common | `dev.gitlive:firebase-common` | `<<VERIFY_LATEST>>` | (same) |
| Firebase Android BOM | `com.google.firebase:firebase-bom` (androidMain/app module only) | `<<VERIFY_LATEST>>` | https://firebase.google.com/support/release-notes/android |
| SKIE | plugin `co.touchlab.skie` | `<<VERIFY_LATEST>>` | https://github.com/touchlab/SKIE/releases |
| BuildKonfig | plugin `com.codingfeline.buildkonfig` (+ `com.codingfeline.buildkonfig:buildkonfig-compiler` for `FieldSpec`) | `<<VERIFY_LATEST>>` | https://github.com/yshrsmz/BuildKonfig/releases |
| Compose Multiplatform | plugin `org.jetbrains.compose` (+ `org.jetbrains.kotlin.plugin.compose`, same version as Kotlin) | `<<VERIFY_LATEST>>` | https://github.com/JetBrains/compose-multiplatform/releases |
| Lifecycle ViewModel (KMP) | `org.jetbrains.androidx.lifecycle:lifecycle-viewmodel` (+ `lifecycle-viewmodel-compose` for Compose usage) | `<<VERIFY_LATEST>>` | https://central.sonatype.com/artifact/org.jetbrains.androidx.lifecycle/lifecycle-viewmodel + https://github.com/JetBrains/compose-multiplatform/releases (ships with CMP releases) |
| DataStore Preferences (KMP) | `androidx.datastore:datastore-preferences-core` (commonMain-safe; `androidx.datastore:datastore-preferences` androidMain only) | `<<VERIFY_LATEST>>` | https://central.sonatype.com/artifact/androidx.datastore/datastore-preferences-core |
| Navigation 3 (Compose-only; artifacts still evolving — verify names, not just versions) | `org.jetbrains.androidx.navigation3:*` (CMP) / `androidx.navigation3:navigation3-runtime`, `navigation3-ui` (Android) | `<<VERIFY_LATEST>>` | https://central.sonatype.com/search?q=navigation3 + https://github.com/JetBrains/compose-multiplatform/releases |
| SQLiter (transitive of SqlDelight native driver; pin only on iOS linker issues) | `co.touchlab:sqliter-driver` | `<<VERIFY_LATEST>>` | https://github.com/touchlab/SQLiter/releases |
| Android Gradle Plugin | `com.android.library` / `com.android.application` | `<<VERIFY_LATEST>>` | https://developer.android.com/build/releases/gradle-plugin |

Maven Central search (any coordinate): `https://central.sonatype.com/search?q=<group>+<artifact>`

## Modern vs Legacy choices

Three templates offer an explicit A/B choice — modern (recommended for new projects) vs legacy (no-androidx-in-shared / match-existing-codebase). Pick per project, and pick consistently (Nav3 assumes ViewModel Option A):

| Concern | Modern (A) | Legacy (B) | Template |
| --- | --- | --- | --- |
| ViewModel | `androidx.lifecycle.ViewModel` in commonMain (`org.jetbrains.androidx.lifecycle:lifecycle-viewmodel`) | Custom `BaseViewModel` expect/actual | `templates/viewmodel.kt.md` |
| SessionManager storage | One common impl on multiplatform DataStore (`datastore-preferences-core`) | Per-platform impls (Android DataStore + iOS NSUserDefaults) | `templates/session-manager.kt.md` |
| Navigation | Navigation 3 (shared Compose UI only) | Sealed `Screen` routes + SwiftUI state switch | `templates/navigation.kt.md` |

## Swift Export watch

JetBrains **Swift Export** is still experimental as of mid-2026: no `Flow` support, and it is mutually exclusive with the Obj-C export that SKIE plugs into — you cannot run both. **SKIE remains the production choice** for Swift interop (sealed → enums, Flow → AsyncSequence, suspend → async). Re-evaluate only when JetBrains declares Swift Export stable AND it covers Flow; until then, do not emit Swift Export config in generated projects.

## Version-check policy

Matches the SKILL.md **Version Resilience Protocol**:

1. **Verify before emitting.** Every version token stays `<<VERIFY_LATEST>>` until checked against the source URL above (WebFetch/WebSearch at generation time).
2. **`gradle/libs.versions.toml` always.** Never inline versions in `build.gradle.kts`.
3. **Prefer BOMs** where they exist (Firebase Android BOM, Compose BOM, Ktor BOM) — one verified version pins the family.
4. **KMP-compat check:** before adding any commonMain dependency, confirm Maven Central lists a `-iosarm64` (and `-iossimulatorarm64`) variant. No iOS variant → androidMain only.
5. **Stamp snippets:** `// Verified <YYYY-MM-DD> via <source-url>` above every emitted dependency block; update this file's review-date comment at the same time.
6. **Lockstep families:** all `dev.gitlive:firebase-*` artifacts share one version ref; `org.jetbrains.kotlin.plugin.serialization` and `...plugin.compose` track the Kotlin version exactly.
7. **Cross-version compatibility (see matrix below):** latest-stable of each library independently is NOT enough — the versions must be compatible with *each other*. Verify every pair before emitting a version set.

## Cross-Version Compatibility Matrix

"Each lib at latest stable" can still produce a broken build (CMP compiled against an older Kotlin, SKIE lagging a Kotlin release, AGP too old for the Gradle in the wrapper). Before finalizing `libs.versions.toml`, verify these pairs against the OFFICIAL matrices:

| Pair | Rule | Official source |
|---|---|---|
| Kotlin ↔ Compose Multiplatform | CMP release notes name the exact supported Kotlin version(s) — if the newest Kotlin isn't listed yet, hold Kotlin back | https://www.jetbrains.com/help/kotlin-multiplatform-dev/compatibility-guide.html + CMP release notes |
| Kotlin ↔ SKIE | SKIE binds to Kotlin compiler internals; its release notes list supported Kotlin versions — SKIE lags new Kotlin releases by days-to-weeks, hold Kotlin back until supported | https://github.com/touchlab/SKIE/releases |
| Kotlin ↔ KSP ↔ Room (Room-KMP projects) | KSP version is prefixed with the exact Kotlin version (`<kotlin>-<ksp>`); mismatched prefix = broken codegen | https://github.com/google/ksp/releases |
| AGP ↔ Gradle | Each AGP release requires a minimum Gradle; check before bumping either | https://developer.android.com/build/releases/gradle-plugin#updating-gradle |
| AGP ↔ compileSdk/targetSdk | targetSdk per current Play policy; Play flags outdated AGP in the App Bundle R8 report ("upgrade AGP" hint) | https://developer.android.com/google/play/requirements/target-sdk |
| Kotlin ↔ kotlinx libs | coroutines/serialization/datetime declare their minimum Kotlin in release notes; usually forgiving, still confirm on major Kotlin bumps | each repo's releases page |

Resolution order when versions conflict: pick **Kotlin** first (newest version supported by BOTH Compose Multiplatform and SKIE), then let plugin-lockstep artifacts follow it, then everything else at latest stable that passes the KMP-compat check.

`scripts/check-versions.sh` verifies latest-stable + iOS-target existence per artifact; the pairwise matrix above is what the assistant must verify with WebFetch at generation time (sources are stable URLs).

## Gradle snippets

**SKIE plugin** (`shared/build.gradle.kts` — better Swift interop: sealed classes → Swift enums, Flow → AsyncSequence, suspend → async):
```kotlin
plugins {
    alias(libs.plugins.kotlinMultiplatform)
    alias(libs.plugins.androidLibrary)
    alias(libs.plugins.sqldelight)
    alias(libs.plugins.kotlinxSerialization)
    id("co.touchlab.skie") version "<<VERIFY_LATEST>>"
    id("com.codingfeline.buildkonfig") version "<<VERIFY_LATEST>>"
}
```

**BuildKonfig** — loads `local.properties` (gitignored) into generated `BuildKonfig.<FIELD>` constants. **Non-secret config only** (cloud names, publishable keys, presets, flags) — values are extractable from the binary; true secrets belong in Cloud Functions Secret Manager (see `templates/api-client.kt.md`):
```kotlin
import com.codingfeline.buildkonfig.compiler.FieldSpec
import java.util.Properties

val localProperties = Properties()
val localPropertiesFile = rootProject.file("local.properties")
if (localPropertiesFile.exists()) {
    localProperties.load(localPropertiesFile.inputStream())
}

buildkonfig {
    packageName = "<pkg>"
    defaultConfigs {
        buildConfigField(FieldSpec.Type.STRING, "CDN_CLOUD_NAME",
            localProperties.getProperty("cdn.cloudName", ""))
        buildConfigField(FieldSpec.Type.STRING, "CDN_UPLOAD_PRESET",
            localProperties.getProperty("cdn.uploadPreset", ""))
        buildConfigField(FieldSpec.Type.STRING, "PUBLIC_API_BASE_URL",
            localProperties.getProperty("api.baseUrl", ""))
        buildConfigField(FieldSpec.Type.STRING, "FEATURE_X_ENABLED", "false")
    }
}
```

Backend (Firebase Functions) versions — `firebase-functions`, `firebase-admin`, `zod`, `typescript`, `vitest`, Node engine — are all `<<VERIFY_LATEST>>` against the npm registry (`https://www.npmjs.com/package/<name>`); see `templates/backend/firebase-functions.md`.

## Templates

### api-client.kt

# External API Client Template

Two variants for calling third-party APIs from the shared module. Pick by one question: **does the API need a secret key?**

> The worked example below uses a weather/forecast provider — a **placeholder domain**, chosen only because it demonstrates merging two independent endpoints in parallel. Substitute your own provider and domain types (`Forecast` → whatever your app fetches); the structure, error mapping, and secret-key rules are what the template teaches.

> **The rule:** third-party API keys NEVER ship in the client binary. Any API that authenticates with a secret key is called from Cloud Functions (variant B), with the key in Secret Manager (`defineSecret`). BuildKonfig is for **non-secret** config only (cloud names, publishable keys, upload presets, feature flags) — anything in BuildKonfig can be extracted from the APK/IPA.

## Variant A — Direct Ktor client (public / no-secret APIs)

**Location:** `shared/src/commonMain/kotlin/<pkg>/data/remote/api/<Provider>Api.kt`

For open APIs (public data, no key, or a key that is explicitly publishable). `HttpClient` comes from Koin (`createHttpClient` in `templates/koin-module.kt.md` — ContentNegotiation + Logging + HttpTimeout already installed).

```kotlin
class OpenWeatherApi(
    private val client: HttpClient,
) {
    private fun toForecastError(t: Throwable, op: ForecastOperation): ForecastError {
        val parsed = ErrorParser.parse(t)   // handles ResponseException -> "HTTP_404" etc.
        return ForecastError(
            message = ForecastErrorMapper.toUserMessage(parsed, op),
            debugInfo = DebugErrorInfo(code = parsed.code, rawMessage = parsed.rawMessage),
        )
    }

    suspend fun getForecast(lat: Double, lng: Double): Result<Forecast, ForecastError> = try {
        val dto: ForecastResponseDto = client.get("https://api.example.com/v1/forecast") {
            parameter("lat", lat)
            parameter("lng", lng)
        }.body()
        Result.Success(dto.toDomain())
    } catch (e: CancellationException) { throw e }
    catch (t: Throwable) {
        Result.Failure(toForecastError(t, ForecastOperation.GET_FORECAST))
    }
}
```

```kotlin
@Serializable
data class ForecastResponseDto(
    val hours: List<HourDto> = emptyList(),
) { fun toDomain(): Forecast = /* map */ }
```

- DTOs in `data/remote/dto/<provider>/`, `@Serializable`, defaults on optional fields, `toDomain()` mappers alongside.
- `ErrorParser` already maps `ClientRequestException` → `HTTP_<status>` and `HttpRequestTimeoutException` → `TIMEOUT` (see `templates/error-handling.kt.md`); extend the provider's `<Domain>ErrorMapper` for API-specific status codes.
- Non-secret config (base URL override, publishable key) may come from `BuildKonfig.<FIELD>`.

## Variant B — Functions-proxy client (secret-key APIs)

**Location:** same `data/remote/api/` package — but the class takes `FirebaseFunctions`, **not** `HttpClient`. The Ktor call to the third party happens server-side (see `templates/backend/firebase-functions.md`); the secret lives in `defineSecret("<PROVIDER>_API_KEY")`.

```kotlin
class WeatherProviderApi(
    private val functions: FirebaseFunctions,
) {
    private fun toForecastError(t: Throwable, op: ForecastOperation): ForecastError { /* as above */ }

    suspend fun getForecast(lat: Double, lng: Double, days: Int = 7): Result<WeeklyForecast, ForecastError> = try {
        // Independent endpoints -> parallel callables
        val (weather, tides) = coroutineScope {
            val w = async { getWeatherPoint(lat, lng, days) }
            val t = async { getTideExtremes(lat, lng, days) }
            w.await() to t.await()
        }
        if (weather is Result.Failure) return Result.Failure(weather.error)
        if (tides is Result.Failure) return Result.Failure(tides.error)

        val merged = mergeToWeekly(
            (weather as Result.Success).data ?: return Result.Failure(ForecastError("Weather is null")),
            (tides as Result.Success).data ?: return Result.Failure(ForecastError("Tides are null")),
        )
        Result.Success(merged)
    } catch (e: CancellationException) { throw e }
    catch (t: Throwable) {
        Result.Failure(toForecastError(t, ForecastOperation.GET_FORECAST))
    }

    private suspend fun getWeatherPoint(lat: Double, lng: Double, days: Int): Result<WeatherResponseDto, ForecastError> = try {
        val result = functions.httpsCallable("getWeatherPoint")
            .invoke(mapOf("lat" to lat, "lng" to lng, "days" to days))
        Result.Success(result.data<WeatherResponseDto>())
    } catch (e: CancellationException) { throw e }
    catch (t: Throwable) { Result.Failure(toForecastError(t, ForecastOperation.GET_FORECAST)) }

    private suspend fun getTideExtremes(lat: Double, lng: Double, days: Int): Result<TidesResponseDto, ForecastError> = try {
        val result = functions.httpsCallable("getTideExtremes")
            .invoke(mapOf("lat" to lat, "lng" to lng, "days" to days))
        Result.Success(result.data<TidesResponseDto>())
    } catch (e: CancellationException) { throw e }
    catch (t: Throwable) { Result.Failure(toForecastError(t, ForecastOperation.GET_FORECAST)) }
}
```

Server side, each callable is a thin proxy: validate input → call the third party with `<PROVIDER>_API_KEY.value()` in the header → return the JSON body as-is (the client's DTO mirrors the provider's response shape). Track quota usage in a Firestore doc if the provider bills per request.

## Choosing a variant

| Signal | Variant |
| --- | --- |
| API key marked "secret" / billed per key / can mutate data | **B — Functions proxy** |
| Publishable key or no key at all | A — Direct Ktor |
| Response needs server-side enrichment (RAG, scoring, caching across users) | B |
| Latency-critical + fully public | A |

Both variants are DI'd identically (`single { <Provider>Api(get()) }`) and consumed by repositories the same way — repositories never know which transport is behind the API class.

### ai-proxy

# AI/LLM Proxy Template

LLM calls (Gemini, Claude, OpenAI...) go through Cloud Functions. The SDK and API key live **only** server-side; the client calls a callable through an api class and caches results locally in SqlDelight.

```
client GeminiApi(functions) ──callable──> Functions: gate -> RAG retrieve -> LLM (retry)
       |                                           -> server cache (TTL) -> validated JSON
       v
SqlDelight prediction cache (keyed by inputs) -> repository decides fetch vs reuse
```

## Server — proxy callable

```ts
const LLM_API_KEY = defineSecret("LLM_API_KEY");

export const getRecommendations = onCall(
  { secrets: [LLM_API_KEY], timeoutSeconds: 60, memory: "512MiB" },
  async (request) => {
    if (!request.auth) throw new HttpsError("unauthenticated", "Must be signed in");
    const { userProfile, items, inputs } = request.data;

    // Precondition gates — stable codes the client maps to typed errors + UI CTAs.
    // Defense-in-depth: client gates first (domain rule), server re-checks.
    if (!userProfile?.fieldA || !userProfile?.fieldB) {
      throw new HttpsError("failed-precondition", "incomplete_profile");
    }
    if (!Array.isArray(inputs) || inputs.length === 0) {
      throw new HttpsError("invalid-argument", "inputs must be a non-empty array");
    }

    // Server cache with TTL (in-memory Map per instance; Firestore for cross-instance)
    const cacheKey = `static-${userProfile.fieldA}-${userProfile.fieldB}-${items[0].id}`;
    const cached = getCachedResult(cacheKey);          // TTL check inside, e.g. 1h
    if (cached) return cached;

    const model = new LlmSdk(LLM_API_KEY.value()).getModel({
      model: MODEL_NAME,
      generationConfig: { responseMimeType: "application/json", responseSchema: {/* strict schema */} },
    });

    const result = await callLlmWithRetry(() => model.generate(prompt), "recommend", 3);
    // callLlmWithRetry: retry ONLY on 429/quota/timeout, exponential backoff 1s/2s/4s;
    // non-retryable errors rethrow immediately. Track token usage fire-and-forget.

    const json = safeJsonParse(result.text());
    // Post-validate: clamp scores, enforce locked IDs, sanitize text, fall back to
    // deterministic output if the LLM response is unusable. Never trust raw LLM JSON.

    setCacheResult(cacheKey, json);
    return json;
  }
);
```

## Client — api class + typed precondition errors

```kotlin
// data/remote/api/GeminiApi.kt — takes FirebaseFunctions, never an LLM SDK
class GeminiApi(private val functions: FirebaseFunctions) {

    private fun toGeminiError(e: Throwable, op: GeminiOperation): GeminiError {
        val parsed = ErrorParser.parse(e)
        // Map server precondition codes -> typed flags that drive UI CTAs
        if (parsed.rawMessage.orEmpty().contains("incomplete_profile", ignoreCase = true)) {
            return GeminiError(
                message = "Complete your profile to unlock AI recommendations.",
                debugInfo = DebugErrorInfo(code = parsed.code, rawMessage = parsed.rawMessage),
                isIncompleteProfile = true,   // UI shows Complete-Profile CTA, not a failure toast
            )
        }
        return GeminiError(GeminiErrorMapper.toUserMessage(parsed, op), DebugErrorInfo(code = parsed.code))
    }

    suspend fun fetchRecommendations(request: RecommendationsRequest): Result<List<Prediction>, GeminiError> = try {
        val result = functions.httpsCallable("getRecommendations").invoke(request)   // @Serializable request
        val response = result.data<RecommendationsResponse>()                        // DTO, not Map
        Result.Success(response.predictions.map { it.toDomain() })
    } catch (e: CancellationException) { throw e }
    catch (t: Throwable) { Result.Failure(toGeminiError(t, GeminiOperation.FETCH_RECOMMENDATIONS)) }
}
```

```kotlin
data class GeminiError(
    override val message: String,
    override val debugInfo: DebugErrorInfo? = null,
    val isIncompleteProfile: Boolean = false,   // one Boolean per server precondition code
) : Error
```

## Client — local prediction cache in SqlDelight

Predictions are expensive; cache them keyed by their inputs and regenerate only when inputs change.

```sql
-- commonMain/sqldelight/.../prediction.sq
CREATE TABLE PredictionEntity (
    predictionID INTEGER PRIMARY KEY AUTOINCREMENT,
    userID TEXT NOT NULL,
    itemID TEXT,
    inputDate TEXT NOT NULL,          -- cache-key columns = the callable's inputs
    inputLat REAL NOT NULL,
    inputLng REAL NOT NULL,
    score INTEGER NOT NULL,
    description TEXT NOT NULL,
    inputsFingerprint TEXT            -- hash of remaining inputs (e.g. item-set fingerprint)
);

getPrediction:
SELECT * FROM PredictionEntity
WHERE userID = ? AND inputDate = ? AND inputLat = ? AND inputLng = ?;

deletePredictionsOlderThan:
DELETE FROM PredictionEntity WHERE inputDate < ?;
```

DAO upserts on the natural key (check-then-update/insert), exposes `getPrediction(inputs)`. Repository flow:

1. Compute the current inputs fingerprint (profile fields + item set + date/location).
2. `dao.getPrediction(...)` — hit with matching fingerprint? Return it, no network.
3. Miss or fingerprint changed (item added/removed, profile edited)? Call `GeminiApi`, upsert results, prune stale rows (`deletePredictionsOlderThan(today)`).

**Regeneration triggers** are explicit domain events, not TTL alone: quiver/profile mutation invalidates the fingerprint; date/location change misses the key naturally.

## RAG context enrichment (server-side)

When answers should be grounded in past data, the vector store (e.g. Qdrant) lives next to the proxy — the client is completely unaware.

```ts
// rag/ragContext.ts — called INSIDE the callable, before prompt assembly
export async function getRAGContext(inputs): Promise<string> {
  try {
    const queryText = renderInputsAsSentence(inputs);
    const vector = (await embedModel.embedContent(queryText)).embedding.values;   // LLM embedding model
    const hits = await qdrant.search(COLLECTION, { vector, limit: 3, with_payload: true });
    if (!hits.length) return "";
    return `PAST SIMILAR CASES (reference only):\n${hits.map((h, i) => `${i + 1}. ${h.payload.text}`).join("\n")}`;
  } catch (e) {
    logger.error("getRAGContext failed:", e?.message);
    return "";   // RAG is enrichment — NEVER fail the request over it
  }
}
```

Secrets `QDRANT_URL` / `QDRANT_API_KEY` via `defineSecret`, declared on the callable. The retrieved context is appended to the prompt; the callable's request/response contract is unchanged, so RAG can be added or removed without touching the KMP client.

### callable-client.kt

# Callable Client Template (KMP side)

How the shared module calls Firebase Cloud Functions callables. Pairs with `templates/backend/firebase-functions.md` (server) and `templates/error-handling.kt.md` (Result/ErrorParser).

**Location:** `shared/src/commonMain/kotlin/<pkg>/data/remote/datasource/<feature>/<Entity>RemoteDataSourceService.kt`

## Pattern

`FirebaseFunctions` (gitlive) is injected via Koin (`single<FirebaseFunctions> { Firebase.functions }`). Every call site is:

1. Build a `@Serializable` request payload (or a plain `mapOf` for trivial payloads).
2. `functions.httpsCallable("<name>").invoke(payload)`.
3. Decode with `result.data<Dto>()` — never `Map`.
4. `try/catch` → `ErrorParser.parse` → `<Domain>ErrorMapper` → `Result.Failure(domainError)`.

```kotlin
class BookingRemoteDataSourceService(
    private val functions: FirebaseFunctions,
) : BookingRemoteDataSource {

    private fun toBookingError(t: Throwable, op: BookingOperation): BookingError {
        val parsed = ErrorParser.parse(t)
        platformLogger("BookingRemote", "${op.name} failed: code=${parsed.code} msg=${parsed.rawMessage}")
        return BookingError(
            message = BookingErrorMapper.toUserMessage(parsed, op),
            debugInfo = DebugErrorInfo(code = parsed.code, rawMessage = parsed.rawMessage),
        )
    }

    // ---- Fire-and-forget style callable (server does all logic) ----
    override suspend fun approve(bookingId: String): Result<Unit, BookingError> = try {
        val payload = mapOf("bookingId" to bookingId)
        functions.httpsCallable("approveBooking").invoke(payload)
        Result.Success(Unit)
    } catch (e: CancellationException) { throw e }
    catch (t: Throwable) {
        Result.Failure(toBookingError(t, BookingOperation.APPROVE))
    }

    // ---- Callable returning a DTO ----
    override suspend fun initiateRental(bookingId: String): Result<InitiateRentalResponse, BookingError> = try {
        val payload = InitiateRentalRequest(bookingId = bookingId)   // @Serializable
        val result = functions.httpsCallable("startRentalInitiate").invoke(payload)
        val dto: InitiateRentalResponseDto = result.data()
        Result.Success(dto.toDomain())
    } catch (e: CancellationException) { throw e }
    catch (t: Throwable) {
        Result.Failure(toBookingError(t, BookingOperation.START_RENTAL))
    }
}
```

## DTOs

```kotlin
@Serializable
data class InitiateRentalRequest(val bookingId: String)

@Serializable
data class InitiateRentalResponseDto(
    val displayCode: String? = null,        // default every nullable — server may omit fields
    val verificationInfo: VerificationInfoDto,
) { fun toDomain(): InitiateRentalResponse = /* map */ }
```

- Request and response DTOs live in `data/remote/dto/<feature>/`. Field names must match the TS callable's zod schema / return shape exactly (use `@SerialName` when they diverge).
- Give every optional field a default so a server rollout that adds/omits fields never crashes old clients.

## Error contract with the server

The server's `withCallable` throws `HttpsError(code, "BUSINESS_CODE")`. On the client this surfaces as `FirebaseFunctionsException`; `ErrorParser` extracts both:

```kotlin
is FirebaseFunctionsException -> ParsedError(t.code.name, t.message, t)
// parsed.code       -> "NOT_FOUND", "FAILED_PRECONDITION", "RESOURCE_EXHAUSTED", "INTERNAL"...
// parsed.rawMessage -> "BOOKING_NOT_FOUND", "ALREADY_APPROVED", "RATE_LIMIT_APPROVEBOOKING"...
```

The `<Domain>ErrorMapper` matches business codes in `"$code $rawMessage"` (see `error-handling.kt.md`). This is why the server puts stable business codes in the message: gRPC codes alone are too coarse for good UX copy.

## Rules

1. **One RemoteDataSourceService per feature**; repository composes it with the local DAO.
2. **Always decode via `result.data<Dto>()`** with kotlinx-serialization DTOs — never parse maps by hand.
3. **Always re-throw `CancellationException`.**
4. **Never leak `FirebaseFunctionsException`** above the data layer — everything returns domain `Result`.
5. **Callable names are string constants shared with the backend** — a typo compiles fine and fails at runtime; keep the names in one `object CallableNames` if the surface grows.
6. Independent callables can run in parallel with `coroutineScope { async { ... } }` — see the Functions-proxy variant in `templates/api-client.kt.md`.

### firebase-functions

# Firebase Cloud Functions Backend Template

TypeScript Functions backend paired with the KMP client. Callables validated by zod, wrapped in a single `withCallable` middleware that normalizes every error into an `HttpsError` with a stable business code the client's `ErrorParser` can match.

## Scaffold

```
functions/
  package.json
  tsconfig.json
  deploy.sh              # secret pre-flight + firebase deploy
  src/
    index.ts             # export * from every feature file
    common.ts            # db, nowMs(), generateCorrelationId()
    logger.ts            # structured log wrapper
    secrets.ts           # all defineSecret() declarations
    schemas/             # one zod schema per callable
    middleware/
      withCallable.ts
      rateLimit.ts
    <feature>.ts         # callables per feature
```

**`package.json`** (versions: `<<VERIFY_LATEST>>` each — npm registry is source of truth):
```json
{
  "name": "functions",
  "engines": { "node": "<<VERIFY_LATEST>>" },
  "main": "lib/index.js",
  "scripts": {
    "build": "tsc",
    "serve": "npm run build && firebase emulators:start --only functions",
    "deploy": "./deploy.sh",
    "deploy:raw": "firebase deploy --only functions",
    "logs": "firebase functions:log",
    "test": "vitest run"
  },
  "dependencies": {
    "firebase-admin": "<<VERIFY_LATEST>>",
    "firebase-functions": "<<VERIFY_LATEST>>",
    "zod": "<<VERIFY_LATEST>>"
  },
  "devDependencies": {
    "typescript": "<<VERIFY_LATEST>>",
    "vitest": "<<VERIFY_LATEST>>",
    "firebase-functions-test": "<<VERIFY_LATEST>>"
  },
  "private": true
}
```

**`tsconfig.json`**: `module`/`moduleResolution: "nodenext"`, `strict: true`, `noImplicitReturns`, `noUnusedLocals`, `outDir: "lib"`, `include: ["src"]`, `exclude: ["src/**/*.test.ts"]`.

**`deploy.sh`**: before `firebase deploy --only functions`, loop over every `defineSecret` name and verify it exists in Secret Manager (`gcloud secrets describe`); abort with instructions if missing. Support `./deploy.sh <functionName>` for single-function deploys.

## withCallable wrapper

One wrapper for every callable: zod validation, per-uid rate limit, error normalization, correlationId.

```ts
// src/middleware/withCallable.ts
import { onCall, CallableRequest, CallableOptions, HttpsError } from "firebase-functions/v2/https";
import type { ZodType } from "zod";
import { generateCorrelationId } from "../common";
import { log } from "../logger";
import { rateLimit, RateLimitOptions } from "./rateLimit";

export interface WithCallableOpts<TReq = unknown> extends CallableOptions {
  name?: string;                       // logical name for structured logs
  schema?: ZodType<TReq>;              // zod schema for request.data
  rateLimit?: Omit<RateLimitOptions, "key"> & { key?: string };
}

type Handler<TReq, TRes> = (
  request: CallableRequest<TReq>,
  ctx: { correlationId: string }
) => Promise<TRes>;

export function withCallable<TReq = any, TRes = any>(
  opts: WithCallableOpts<TReq>,
  handler: Handler<TReq, TRes>
) {
  const { name, schema, rateLimit: rl, ...rest } = opts;
  return onCall<TReq, Promise<TRes>>(rest, async (request) => {
    const correlationId = generateCorrelationId();
    try {
      if (rl && request.auth?.uid) {
        await rateLimit(request.auth.uid, { ...rl, key: rl.key ?? name ?? "anon" });
      }
      if (schema) {
        const parsed = schema.safeParse(request.data);
        if (!parsed.success) {
          const issue = parsed.error.issues[0];
          const path = issue?.path?.join(".") ?? "data";
          throw new HttpsError("invalid-argument",
            `INVALID_${path.toUpperCase()}: ${issue?.message ?? "validation_failed"}`);
        }
        (request as { data: TReq }).data = parsed.data;
      }
      return await handler(request, { correlationId });
    } catch (err) {
      if (err instanceof HttpsError) {
        log.warn("callable.httpsError", { name, correlationId, uid: request.auth?.uid, code: err.code, message: err.message });
        throw err; // stable business codes pass through untouched
      }
      // Optional: map third-party SDK errors (Stripe etc.) to HttpsError here.
      const message = err instanceof Error ? err.message : String(err);
      log.error("callable.unhandled", { name, correlationId, uid: request.auth?.uid, message });
      throw new HttpsError("internal", "INTERNAL_ERROR", { correlationId });
    }
  });
}
```

**Rate limiter** (`middleware/rateLimit.ts`): Firestore token bucket, doc `rateLimits/{uid}_{key}`, atomic via `runTransaction`, throws `HttpsError("resource-exhausted", "RATE_LIMIT_<KEY>")` when empty. Cost: 1 read + 1 write per call — fine for booking/payment callables, do NOT use on chat/per-message endpoints.

## Usage: schema-per-callable convention

Every callable gets exactly one zod schema in `src/schemas/<feature>.ts`:

```ts
// src/schemas/booking.ts
export const approveBookingSchema = z.object({ bookingId: z.string().min(1) });

// src/booking.ts
export const approveBooking = withCallable(
  { name: "approveBooking", schema: approveBookingSchema,
    rateLimit: { capacity: 5, refillPerSec: 0.1 } },
  async (req, { correlationId }) => {
    const uid = req.auth?.uid;
    if (!uid) throw new HttpsError("unauthenticated", "Must be signed in");

    const snap = await db.collection("bookings").doc(req.data.bookingId).get();
    if (!snap.exists) throw new HttpsError("not-found", "BOOKING_NOT_FOUND");
    if (snap.data()!.ownerId !== uid) throw new HttpsError("permission-denied", "NOT_A_PARTICIPANT");
    if (snap.data()!.status === "approved") throw new HttpsError("failed-precondition", "ALREADY_APPROVED");
    // ...transactional write...
    return { ok: true };
  }
);
```

**Business codes are the API contract.** `BOOKING_NOT_FOUND`, `ALREADY_APPROVED`, `NOT_A_PARTICIPANT` — SCREAMING_SNAKE, placed in the HttpsError *message*, matched by the client's `<Domain>ErrorMapper` (see `templates/error-handling.kt.md`). Never change one without updating the client mapper.

## Callable vs direct Firestore

| Operation | Path |
| --- | --- |
| Reads, list screens, live subscriptions | Direct Firestore snapshot listeners from the KMP client (gitlive). Cheap, realtime, offline-cached. |
| Writes owned by a single user with simple rules | Direct Firestore write + security rules. |
| Writes enforcing cross-user invariants (approve someone else's booking, state machines) | **Callable.** Rules can't express multi-doc invariants safely. |
| Anything touching money, quotas, or secrets | **Callable** (or provider webhook handled in Functions). Client never computes prices or mutates privileged state. |

## Testing

- `firebase emulators:start --only functions,firestore` + a seed script for local flows.
- vitest for unit tests (schemas, pure logic) and `.int.test.ts` files against the emulator; exclude test files from `tsconfig` so they don't deploy.

### image-upload

# Signed CDN Image Upload Template (Cloudinary-style)

Direct-to-CDN uploads with server-issued signatures. Image bytes never pass through your backend; the CDN secret never touches the client.

```
client ──(1) callable: getUploadSignature──> Functions (defineSecret CDN_SECRET)
client <──── {signature, timestamp, apiKey, cloudName, folder, expiresAtMs} ────
client ──(2) Ktor multipart POST bytes + signature──> CDN upload endpoint
client <──────────── {secure_url, public_id} ─────────────
client ──(3) stores secureUrl (+publicId) in the domain model / Firestore──>
delete: client ──callable: deleteCdnAsset──> Functions (protected-asset guard, secret-side destroy)
```

## Server — signature callable

```ts
export const getUploadSignature = onCall(
  { secrets: [CDN_SECRET, CDN_KEY, CDN_NAME, CDN_UPLOAD_PRESET] },
  async (request) => {
    if (!request.auth) throw new HttpsError("unauthenticated", "Must be signed in");

    // Folder allow-list — client cannot write outside these
    const allowed = new Set(["<entities>", "profiles", "reports"]);
    const folder = allowed.has(request.data?.folder) ? request.data.folder : "<entities>";

    const validForSeconds = 10 * 60;                    // short-lived; client may cache until expiresAtMs
    const timestamp = Math.floor(Date.now() / 1000);

    // Sign ONLY what the client must send to the CDN — minimal + deterministic
    const paramsToSign = { timestamp, folder, upload_preset: CDN_UPLOAD_PRESET.value() };
    const signature = cdn.utils.api_sign_request(paramsToSign, CDN_SECRET.value());

    return {
      signature, timestamp, validForSeconds,
      expiresAtMs: (timestamp + validForSeconds) * 1000,
      apiKey: CDN_KEY.value(),      // public identifier — safe to return
      cloudName: CDN_NAME.value(),  // safe to return
      folder,
      uploadPreset: CDN_UPLOAD_PRESET.value(),
      // NEVER return CDN_SECRET — server-only.
    };
  }
);
```

## Server — delete callable with protected-asset guard

```ts
// cdnProtection.ts — single source of truth for shared assets that must never be deleted
const PROTECTED_PREFIXES = ["<entity>_default"];
export function isProtectedAsset(publicId: string): boolean {
  if (publicId.startsWith("defaults/")) return true;
  const base = publicId.split("/").pop() ?? "";
  // CDN appends hash suffixes on upload (x_default -> x_default_agp8dr): prefix-match, not exact.
  return PROTECTED_PREFIXES.some((p) => base.startsWith(p));
}

export const deleteCdnAsset = onCall({ secrets: [CDN_SECRET, CDN_KEY, CDN_NAME] }, async (request) => {
  if (!request.auth) throw new HttpsError("unauthenticated", "Must be signed in");
  const publicId = normalizePublicId(request.data?.publicId ?? extractPublicIdFromUrl(request.data?.url));
  if (isProtectedAsset(publicId)) return { ok: true, result: "protected" };
  const result = await cdn.uploader.destroy(publicId, { invalidate: true });
  if (result.result !== "ok" && result.result !== "not found")
    throw new HttpsError("internal", `CDN delete failed: ${result.result}`);
  return { ok: true, result: result.result };
});
```

Normalize defensively: accept full URL or bare publicId, strip version segment (`v123456`), querystring, extension, leading slashes; throw `invalid-argument` on garbage.

## Client — signature via callable, upload via Ktor multipart

```kotlin
// data/remote/api/CdnApi.kt
class CdnApi(
    private val functions: FirebaseFunctions,
    private val client: HttpClient,
) {
    suspend fun getSignature(folder: String): Result<UploadSignatureDto, Error> = try {
        val dto = functions.httpsCallable("getUploadSignature")
            .invoke(mapOf("folder" to folder))
            .data<UploadSignatureDto>()
        Result.Success(dto)
    } catch (e: CancellationException) { throw e }
    catch (t: Throwable) { Result.Failure(ApiError(ErrorParser.parse(t).rawMessage ?: "Signature failed")) }

    suspend fun uploadImage(bytes: ByteArray, sig: UploadSignatureDto): Result<UploadedImage, Error> = try {
        val response: CdnUploadResponseDto = client.submitFormWithBinaryData(
            url = "https://api.cdn.example/v1_1/${sig.cloudName}/image/upload",
            formData = formData {
                append("file", bytes, Headers.build {
                    append(HttpHeaders.ContentType, "image/jpeg")
                    append(HttpHeaders.ContentDisposition, "filename=upload.jpg")
                })
                append("api_key", sig.apiKey)
                append("timestamp", sig.timestamp.toString())
                append("signature", sig.signature)
                append("folder", sig.folder)
                append("upload_preset", sig.uploadPreset)
            }
        ).body()
        Result.Success(UploadedImage(secureUrl = response.secureUrl, publicId = response.publicId))
    } catch (e: CancellationException) { throw e }
    catch (t: Throwable) { Result.Failure(ApiError(ErrorParser.parse(t).rawMessage ?: "Upload failed")) }

    suspend fun deleteImage(publicId: String?, url: String): Result<Unit, Error> = try {
        functions.httpsCallable("deleteCdnAsset").invoke(mapOf("publicId" to publicId, "url" to url))
        Result.Success(Unit)
    } catch (e: CancellationException) { throw e }
    catch (t: Throwable) { Result.Failure(ApiError(ErrorParser.parse(t).rawMessage ?: "Delete failed")) }
}
```

Domain models store only `secureUrl` (and optionally `publicId` for later deletion) — never CDN credentials or signatures.

## Rules

1. **CDN secret exists only server-side** (`defineSecret`). `apiKey`/`cloudName`/`uploadPreset` are public identifiers — fine in BuildKonfig or in the signature response.
2. **Signatures are short-lived.** Return `expiresAtMs`; client may cache the signature until then and refresh proactively.
3. **Folder allow-list server-side** — never sign a client-chosen arbitrary folder.
4. **Delete only via callable.** The guard file is the single source of truth for protected shared assets; both per-item delete and account-deletion cascade must call it.
5. Upload bytes go client → CDN directly; keep Functions out of the byte path (cost + 10MB callable payload limit).

### error-handling.kt

# Error Handling Pattern (Production-Grade)

Two-layer parse-then-map. Battle-tested for Firebase + Ktor + local DB.

**Layers:**
1. `Result<R, E : Error>` — outcome
2. `Error` interface — user-facing message + optional debug info
3. `ParsedError` — `{code, rawMessage, cause}`
4. `ErrorParser` — one global: `Throwable → ParsedError`
5. `<Domain>ErrorMapper` — one per feature: `(ParsedError, <Domain>Operation) → user message`

## Root types

**`shared/src/commonMain/kotlin/<pkg>/core/Result.kt`**
```kotlin
sealed interface Result<out R, out E> {
    data class Success<R>(val data: R?) : Result<R, Nothing>
    data class Failure<E : Error>(val error: E?) : Result<Nothing, E>
}
```

**`shared/src/commonMain/kotlin/<pkg>/core/Error.kt`**
```kotlin
interface Error {
    val message: String
    val debugInfo: DebugErrorInfo? get() = null
}

data class DebugErrorInfo(
    val code: String? = null,
    val rawMessage: String? = null,
    val stackTrace: String? = null,
    val extra: Map<String, String> = emptyMap(),
)
```

## Global parser

**`shared/src/commonMain/kotlin/<pkg>/data/remote/error/ParsedError.kt`**
```kotlin
data class ParsedError(
    val code: String?,
    val rawMessage: String?,
    val cause: Throwable?,
)
```

**`shared/src/commonMain/kotlin/<pkg>/data/remote/error/ErrorParser.kt`**
```kotlin
object ErrorParser {
    fun parse(t: Throwable): ParsedError = when (t) {
        is FirebaseFunctionsException -> ParsedError(t.code.name, t.message, t)
        is FirebaseAuthException -> ParsedError(extractAuthCode(t.message), t.message, t)
        is FirebaseFirestoreException -> ParsedError(null, t.message, t)
        is ClientRequestException -> ParsedError("HTTP_${t.response.status.value}", t.message, t)
        is HttpRequestTimeoutException -> ParsedError("TIMEOUT", t.message, t)
        else -> ParsedError(null, t.message, t)
    }

    private fun extractAuthCode(msg: String?): String? {
        if (msg.isNullOrEmpty()) return null
        return Regex("""\[auth/([^\]]+)\]""").find(msg)?.groupValues?.getOrNull(1)
    }
}
```

## Per-domain mapper

**`shared/src/commonMain/kotlin/<pkg>/utils/errorMappers/<Domain>ErrorMapper.kt`**
```kotlin
// Must cover every operation the feature's data sources reference — the CRUD
// templates use FETCH, GET_BY_ID, UPSERT, DELETE; add domain-specific ops on top.
enum class BookingOperation {
    FETCH, GET_BY_ID, UPSERT, DELETE, APPROVE, REJECT, CANCEL,
    START_RENTAL, VERIFY_CODE, END_RENTAL, GENERIC,
}

object BookingErrorMapper {
    fun toUserMessage(
        parsed: ParsedError,
        operation: BookingOperation = BookingOperation.GENERIC,
    ): String {
        val code = parsed.code?.uppercase()?.replace("-", "_") ?: ""
        val raw = parsed.rawMessage?.uppercase() ?: ""
        val combined = "$code $raw"

        return when {
            "BOOKING_NOT_FOUND" in combined -> "This booking could not be found."
            "NOT_A_PARTICIPANT" in combined -> "You don't have permission for this booking."
            "ALREADY_APPROVED" in combined -> "This booking has already been approved."
            "ALREADY_CANCELED" in combined -> "This booking has already been canceled."
            "VERIFICATION_EXPIRED" in combined -> "The verification code has expired."
            "INVALID_CODE" in combined -> "The code you entered is incorrect."
            "UNAVAILABLE" in combined -> "Check your network connection and try again."
            "PERMISSION_DENIED" in combined -> "You don't have permission for this action."
            "TIMEOUT" in combined -> "Request timed out. Try again."
            else -> when (operation) {
                BookingOperation.FETCH -> "Unable to load bookings. Try again."
                BookingOperation.APPROVE -> "Failed to approve booking. Try again."
                BookingOperation.REJECT -> "Failed to reject booking. Try again."
                BookingOperation.CANCEL -> "Failed to cancel booking. Try again."
                BookingOperation.VERIFY_CODE -> "Failed to verify code. Try again."
                BookingOperation.START_RENTAL -> "Failed to start rental. Try again."
                BookingOperation.END_RENTAL -> "Failed to end rental. Try again."
                BookingOperation.UPSERT -> "Failed to save booking. Try again."
                BookingOperation.DELETE -> "Failed to delete booking. Try again."
                BookingOperation.GET_BY_ID -> "Could not load this booking. Try again."
                BookingOperation.GENERIC -> "Something went wrong. Try again."
            }
        }
    }
}
```

Create one `<Domain>ErrorMapper` per feature. Each has its own `<Domain>Operation` enum.

## Concrete domain Error class

**`shared/src/commonMain/kotlin/<pkg>/domain/model/<feat>/<Feature>Error.kt`**
```kotlin
data class BookingError(
    override val message: String,
    override val debugInfo: DebugErrorInfo? = null,
) : Error

fun bookingError(parsed: ParsedError, op: BookingOperation) = BookingError(
    message = BookingErrorMapper.toUserMessage(parsed, op),
    debugInfo = DebugErrorInfo(
        code = parsed.code,
        rawMessage = parsed.rawMessage,
        stackTrace = parsed.cause?.stackTraceToString(),
    ),
)
```

## Usage in RemoteDataSource (where the pipeline runs for remote calls)

Remote data source suspend methods **never throw across the boundary** (except rethrowing `CancellationException`). Each one catches, parses, maps, and returns `Result` — see `templates/remote-datasource.kt.md`:

```kotlin
class BookingRemoteDataSourceService(/* ... */) : BookingRemoteDataSource {

    private fun toBookingError(e: Throwable, operation: BookingOperation): BookingError {
        val parsed = ErrorParser.parse(e)
        platformLogger("BookingRemote", "${operation.name} failed: code=${parsed.code}")
        return bookingError(parsed, operation)
    }

    override suspend fun approve(bookingId: String): Result<Unit, Error> = try {
        functions.httpsCallable("approveBooking").invoke(mapOf("bookingId" to bookingId))
        Result.Success(Unit)
    } catch (e: CancellationException) { throw e }
    catch (e: Throwable) { Result.Failure(toBookingError(e, BookingOperation.APPROVE)) }
}
```

## Usage in Repository

The repository consumes `Result` from the remote data source as-is, and applies the **same** pipeline to local DB throwables:

```kotlin
// Remote call: already a Result — just forward (or map data).
override suspend fun approve(bookingId: String): Result<Unit, Error> =
    remote.approve(bookingId)

// Local DB flow: repository owns the catch → parse → map.
override fun observeAll(): Flow<Result<List<Booking>, Error>> =
    local.observeByOwner(uid)
        .map<List<Booking>, Result<List<Booking>, Error>> { Result.Success(it) }
        .catch { emit(Result.Failure(bookingError(ErrorParser.parse(it), BookingOperation.FETCH))) }
```

## Usage in ViewModel

```kotlin
scope.launch {
    when (val r = useCases.approve(bookingId)) {
        is Result.Success -> _events.send("Approved")
        is Result.Failure -> {
            _events.send(r.error?.message ?: "Unknown")
            r.error?.debugInfo?.let { platformLogger("approve failed", it.toString()) }
        }
    }
}
```

## Rules

1. **Never throw across data → domain.** Remote data source methods catch → `ErrorParser.parse` → `<Domain>ErrorMapper` → `Result.Failure`. Repository applies the same pipeline to local DB throwables. Nothing above the data layer ever sees a raw `Throwable.message`.
2. **Always re-throw `CancellationException`.**
3. **`ErrorParser` global.** Extend `when` when new SDK exception types appear.
4. **One `Mapper` per feature.** In `utils/errorMappers/`.
5. **`<Domain>Operation` enum** — enumerate every operation for operation-aware fallbacks.
6. **Business codes matched in `combined` string** — backend/Firebase Functions return codes like `BOOKING_NOT_FOUND`.
7. **`DebugErrorInfo` for logging only.** Never render to UI. Ship to Crashlytics/Sentry.
8. **`message` field is UI-ready.** For i18n later, replace with resource keys at presentation layer.
### feature-spec

# Feature Spec Template

**Location:** `.claude/docs/<feature>/spec.md` — OUTSIDE the feature's source tree, versioned in git.

The spec is the contract for a feature. It is written BEFORE the code (see `checklists/new-feature.md`) and updated with EVERY change to the feature (see `checklists/modify-feature.md`). Code and spec must never drift: if the code changes behavior, the spec gets a version bump + changelog entry in the same commit.

## Template

```markdown
# <Feature> Spec

| | |
|---|---|
| **Version** | 1.0.0 |
| **Status** | Draft \| Approved \| Implemented \| Deprecated |
| **Created** | <YYYY-MM-DD> |
| **Modified** | <YYYY-MM-DD> |

## Goals

- <What this feature must do, one bullet per user-visible outcome>

## Non-goals

- <Explicitly out of scope — prevents scope creep and "while I'm here" edits>

## Design Decisions

| Decision | Rationale | Rejected alternatives |
|---|---|---|
| Offline-first with `sync_state` columns | Usable without network; optimistic writes | Online-first (blocks UX on network); hybrid TTL cache (stale reads unacceptable here) |
| <Entity> owns `updatedAt` for conflict resolution | Last-write-wins needs a comparable stamp | Vector clocks (overkill for single-user data) |

## Requirements

### R1 — <short name>

- **GIVEN** <precondition / state>
- **WHEN** <action / event>
- **THEN** <observable outcome>

### R2 — <short name>

- **GIVEN** a signed-in user with no network
- **WHEN** they create a <Entity>
- **THEN** the item appears immediately with `PENDING_CREATE`, and syncs when network returns

## Changelog

| Version | Date | Change |
|---|---|---|
| 1.0.0 | <YYYY-MM-DD> | Initial spec |
```

## Rules

1. **One spec per feature**, at `.claude/docs/<feature>/spec.md`. Never inside `shared/src/`.
2. **Semver-ish versioning:** patch = clarification, minor = new requirement, major = changed/removed behavior.
3. **Requirements are GIVEN/WHEN/THEN** — testable, each maps to at least one unit/UI test.
4. **Design Decisions table records the "why"** — including what was rejected, so the next agent doesn't re-litigate.
5. **Every code change to the feature = version bump + changelog entry** in the same commit (`checklists/modify-feature.md`).

### koin-module.kt

# Koin AppModule Template

**Location:** `shared/src/commonMain/kotlin/<pkg>/di/AppModule.kt`

## Entry Point

```kotlin
fun initKoin(config: KoinAppDeclaration? = null) {
    startKoin {
        config?.invoke(this)
        modules(appModules())
    }
}

fun appModules() = listOf(commonModule, platformModule, coroutineModule)

expect val platformModule: Module
```

## coroutineModule

```kotlin
val coroutineModule = module {
    single<CoroutineScope>(named("app")) { CoroutineScope(SupervisorJob() + Dispatchers.Default) }
}
```

## commonModule (skeleton)

```kotlin
val commonModule = module {
    // ---- Core ----
    single { Json { ignoreUnknownKeys = true; isLenient = true } }
    single { createHttpClient(get(), get()) }

    // ---- Utils ----
    single { IdGenerator() }
    single { SyncErrorBus() }

    // ---- Session ----
    single<SessionManager> { SessionManagerImpl(get()) }
    // Domain-owned port used by use cases (see templates/usecase.kt.md):
    single<SessionProvider> { get<SessionManager>() }

    // ---- Firebase (if using gitlive) ----
    single<FirebaseAuth> { Firebase.auth }
    single<FirebaseFirestore> { Firebase.firestore }
    single<FirebaseFunctions> { Firebase.functions }

    // ---- SqlDelight ----
    single { <Pkg>Database(driver = get()) }
    single { get<<Pkg>Database>().<entity>Queries }
    single { <Entity>Dao(queries = get()) }

    // ---- Remote DataSources ----
    single<<Entity>RemoteDataSource> { <Entity>RemoteDataSourceService(get(), get()) }

    // ---- Repositories ----
    single<<Entity>Repository> {
        <Entity>RepositoryImpl(
            remote = get(),
            local = get(),
            sessionManager = get(),
            applicationScope = get(named("app")),
            idGenerator = get(),
            syncErrorBus = get(),
        )
    }

    // ---- UseCases ----
    single { Observe<Entities>UseCase(get()) }
    single { Create<Entity>UseCase(get(), get(), get()) }
    single { Delete<Entity>UseCase(get()) }
    single { ValidateSessionUseCase(get(), get()) }
    single { StartSyncsUseCase(get()) }
    single { StopSyncsUseCase(get()) }
    single { GetUserProfileUseCase(get()) }

    // ---- UseCases bundles ----
    single { <Feature>UseCases(observe = get(), create = get(), delete = get()) }

    // ---- Shell VM (single!) ----
    single {
        MainViewModel(
            sessionManager = get(),
            startSyncsUseCase = get(),
            stopSyncsUseCase = get(),
            validateSessionUseCase = get(),
            getUserProfileUseCase = get(),
            notificationHandler = get(),
        )
    }

    // ---- Feature ViewModels (factory!) ----
    factory { <Feature>ViewModel(get()) }
}

fun createHttpClient(engine: HttpClientEngine, json: Json) = HttpClient(engine) {
    install(ContentNegotiation) { json(json) }
    install(Logging) { level = LogLevel.INFO }
    install(HttpTimeout) {
        connectTimeoutMillis = 30_000
        socketTimeoutMillis = 60_000
        requestTimeoutMillis = 60_000
    }
}
```

## Platform Modules

**`androidMain/.../di/AppModule.android.kt`**
```kotlin
actual val platformModule: Module = module {
    single<HttpClientEngine> { OkHttp.create() }
    single<SqlDriver> { DatabaseDriverFactory(androidContext()).createDriver() }
    single { KeyValueStorage(androidContext()) }
}
```

**`iosMain/.../di/AppModule.ios.kt`**
```kotlin
actual val platformModule: Module = module {
    single<HttpClientEngine> { Darwin.create() }
    single<SqlDriver> { DatabaseDriverFactory().createDriver() }
    single { KeyValueStorage() }
}
```

## App-Side Init

**Android `MyApplication.kt`:**
```kotlin
class MyApplication : Application() {
    override fun onCreate() {
        super.onCreate()
        initKoin {
            androidContext(this@MyApplication)
            androidLogger()
        }
    }
}
```

## KoinHelper (iosMain) — Swift entry points

Swift can't call Koin's `get<T>()` directly, so expose top-level factory functions from `iosMain`. SKIE/ObjC export surfaces them as `KoinHelperKt.*`.

**`shared/src/iosMain/kotlin/<pkg>/di/KoinHelper.kt`**
```kotlin
package <pkg>.di

import org.koin.mp.KoinPlatform
import org.koin.core.parameter.parametersOf

fun doInitKoin() = initKoin()

// One top-level function per ViewModel Swift needs:
fun <feature>ViewModel(): <Feature>ViewModel = KoinPlatform.getKoin().get()

// With runtime parameters (matches `factory { params -> ... }` definitions):
fun <feature>DetailViewModel(id: String): <Feature>DetailViewModel =
    KoinPlatform.getKoin().get(parameters = { parametersOf(id) })

// Non-ViewModel singletons Swift needs directly:
fun sessionManager(): SessionManager = KoinPlatform.getKoin().get()
fun syncErrorBus(): SyncErrorBus = KoinPlatform.getKoin().get()
```

Swift usage:
```swift
let vm = KoinHelperKt.<feature>ViewModel()
let detailVm = KoinHelperKt.<feature>DetailViewModel(id: itemId)
```

## App-Side Init (continued)

**iOS `iOSApp.swift`:**
```swift
init() { KoinHelperKt.doInitKoin() }
```
### main-viewmodel.kt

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

### navigation.kt

# Cross-Platform Navigation Template

**Which navigation model?**

| UI strategy | Choose |
| --- | --- |
| Shared Compose Multiplatform UI (Q5 option 1) | **Navigation 3** — see the Nav3 section below |
| Compose on Android + SwiftUI on iOS (Q5 option 2) | Sealed `Screen` routes + state-driven SwiftUI switch (sections below). Nav3 is Compose-only — it cannot drive a SwiftUI screen. |

---

## Compose + SwiftUI split (Q5 option 2) — primary path

Android navigates with **routes** (Navigation-Compose NavHost); iOS navigates by **state** (SwiftUI switching on the shell VM's resolved destination). Both gate on the same `MainViewModel` StateFlows and consume the same `AppNavigationEvent` one-shots. Concepts: `reference/navigation-and-shell.md`; shell VM: `templates/main-viewmodel.kt.md`.

## Android — Screen.kt (route table)

**`composeApp/src/androidMain/kotlin/<pkg>/presentation/navigation/Screen.kt`**
```kotlin
sealed class Screen(
    val route: String,
    val title: String = "",
    val showInBottomBar: Boolean = false,
) {
    // Auth
    object Login : Screen("login_screen")
    object Register : Screen("register_screen")
    object CompleteRegister : Screen("complete_register_screen")

    // Tabs
    object Home : Screen("home_screen", "<AppName>", true)
    object Items : Screen("items_screen", "Items", true)
    object Profile : Screen("profile_screen", "Profile", true)

    // Arg routes: pattern route + createRoute() builder
    object ItemDetails : Screen("item_details_screen/{itemId}", "Details") {
        fun createRoute(itemId: String) = "item_details_screen/$itemId"
    }
    object Chat : Screen("chat_screen/{chatId}?counterpartyName={counterpartyName}") {
        fun createRoute(chatId: String, counterpartyName: String? = null): String {
            var route = "chat_screen/$chatId"
            if (!counterpartyName.isNullOrBlank()) route += "?counterpartyName=${Uri.encode(counterpartyName)}"
            return route
        }
    }
}
```

## Android — AppNavigation.kt (NavHost gated on shell VM)

**`composeApp/src/androidMain/kotlin/<pkg>/presentation/navigation/AppNavigation.kt`**
```kotlin
@Composable
fun AppNavigation(mainViewModel: MainViewModel = koinInject()) {   // shell VM is a Koin single
    val navController = rememberNavController()
    val uid by mainViewModel.uidState.collectAsState()
    val isInitialCheckDone by mainViewModel.isInitialCheckDone.collectAsState()
    val isAppReady by mainViewModel.isAppReady.collectAsState()
    val isProfileIncomplete by mainViewModel.isProfileIncomplete.collectAsState()
    val navigationEvent by mainViewModel.navigationEvent.collectAsState(initial = null)

    // Derive one destination from the shell state; null = still bootstrapping.
    val appUiState by remember(uid, isProfileIncomplete, isInitialCheckDone, isAppReady) {
        derivedStateOf {
            val stillLoading = !isInitialCheckDone || !isAppReady
            val destination = when {
                stillLoading -> null
                uid == null -> AppDestination.Login
                isProfileIncomplete -> AppDestination.CompleteRegister
                else -> AppDestination.Home
            }
            AppUiState(isLoading = stillLoading, destination = destination)
        }
    }

    // Pin startDestination to the FIRST resolved destination; never mount
    // NavHost while destination == null or Login flashes for one frame.
    val startDestination = remember(appUiState.destination != null) {
        appUiState.destination?.toRoute() ?: Screen.Login.route
    }

    // React to later destination changes (logout, profile completed).
    LaunchedEffect(appUiState) {
        val dest = appUiState.destination ?: return@LaunchedEffect
        navController.navigateSafe(dest.toRoute()) { popUpTo(0) { inclusive = true } }
    }

    // Deep-link consumption: navigate, then consume so it never replays.
    LaunchedEffect(navigationEvent) {
        navigationEvent?.let { event ->
            when (event) {
                AppNavigationEvent.NavigateToHome ->
                    navController.navigateSafe(Screen.Home.route)
                is AppNavigationEvent.NavigateToDetails ->
                    navController.navigateSafe(Screen.ItemDetails.createRoute(event.itemId))
                is AppNavigationEvent.NavigateToChat ->
                    navController.navigateSafe(
                        Screen.Chat.createRoute(event.conversationId, event.counterpartyName)
                    ) { popUpTo(Screen.Home.route); launchSingleTop = true }
                is AppNavigationEvent.NavigateToRequests ->
                    navController.navigateSafe("${Screen.Items.route}?tab=${event.subTabIndex}")
            }
            mainViewModel.consumeNavigationEvent()
        }
    }

    Scaffold(/* bottomBar shown when currentRoute matches showInBottomBar screens */) {
        if (appUiState.destination != null) {
            NavHost(navController, startDestination = startDestination) {
                composable(Screen.Login.route) { LoginScreen(/* ... */) }
                composable(Screen.Home.route) { HomeScreen(/* ... */) }
                composable(Screen.ItemDetails.route) { back ->
                    ItemDetailsScreen(itemId = back.arguments?.getString("itemId").orEmpty())
                }
            }
        } else {
            BrandedLoadingScreen()   // splash / bootstrap
        }
    }
}
```

Call `mainViewModel.onAppForeground()` from `MainActivity.onStart()`.

## iOS — MainViewModelWrapper.swift (SKIE AsyncSequence bridge)

**`iosApp/iosApp/Screens/Main/MainViewModelWrapper.swift`**
```swift
@MainActor
final class MainViewModelWrapper: ObservableObject {
    let viewModel: MainViewModel                    // Koin single via KoinKt.mainViewModel()

    @Published var uid: String? = nil
    @Published var isInitialCheckDone = false
    @Published var isAppReady = false
    @Published var isProfileIncomplete = false
    @Published var navigationEvent: AppNavigationEvent? = nil

    private var tasks: [Task<Void, Never>] = []

    /// State-driven routing target. nil = show loading overlay.
    var resolvedDestination: AppDestination? {
        if !isInitialCheckDone || !isAppReady { return nil }
        if uid == nil { return AppDestination.Login() }
        if isProfileIncomplete { return AppDestination.CompleteRegister() }
        return AppDestination.Home()
    }

    init() {
        self.viewModel = KoinKt.mainViewModel()
        // SKIE exposes StateFlow as AsyncSequence — one Task per flow.
        tasks.append(Task { for await value in viewModel.uidState { self.uid = value } })
        tasks.append(Task { for await value in viewModel.isInitialCheckDone {
            self.isInitialCheckDone = value?.boolValue ?? false } })
        tasks.append(Task { for await value in viewModel.isAppReady {
            self.isAppReady = value?.boolValue ?? false } })
        tasks.append(Task { for await value in viewModel.isProfileIncomplete {
            self.isProfileIncomplete = value?.boolValue ?? false } })
        tasks.append(Task { for await event in viewModel.navigationEvent {
            guard let event else { continue }       // nil = consumed marker, ignore
            self.navigationEvent = event } })
    }

    deinit { tasks.forEach { $0.cancel() } }
    // MainViewModel is a Koin single — never call clear() on it.

    func willEnterForeground() { viewModel.onAppForeground() }
    func didEnterBackground() { viewModel.stopSyncs() }
    func clearNavigationEvent() {
        navigationEvent = nil
        viewModel.consumeNavigationEvent()
    }
}
```

## iOS — AppNavigationView.swift (state-driven switch)

**`iosApp/iosApp/Navigation/AppNavigationView.swift`**
```swift
struct AppNavigationView: View {
    @EnvironmentObject var mainViewModel: MainViewModelWrapper
    @State private var path = NavigationPath()
    @State private var selectedTab: AppRoute = .home

    // App-scoped tab VMs: created lazily once uid exists + destination == .home,
    // reset to nil on SUSTAINED logout (uid == nil AND isInitialCheckDone) so
    // transient nil flickers during foreground revalidation don't thrash them.
    @State private var homeViewModel: HomeViewModelWrapper? = nil

    var body: some View {
        ZStack {
            NavigationStack(path: $path) { mainContentView }
            if mainViewModel.resolvedDestination == nil { LoadingOverlay() }
        }
        .onReceive(mainViewModel.$navigationEvent) { event in
            if let event {
                handleNavigationEvent(event)
                mainViewModel.clearNavigationEvent()      // consume exactly once
            }
        }
        .onChange(of: mainViewModel.resolvedDestination) { _ in ensureTabVMsIfNeeded() }
    }

    @ViewBuilder private var mainContentView: some View {
        if let destination = mainViewModel.resolvedDestination {
            switch onEnum(of: destination) {              // SKIE sealed-class switch
            case .login: LoginFlowView()
            case .completeRegister: CompleteRegisterScreen(
                onDone: { mainViewModel.viewModel.signalProfileComplete() })
            case .home: tabBarView                        // uses lazily-built tab VMs
            }
        }
    }

    private func handleNavigationEvent(_ event: AppNavigationEvent) {
        switch onEnum(of: event) {
        case .navigateToHome: selectedTab = .home
        case .navigateToDetails(let e): path.append(AppRoute.details(id: e.itemId))
        case .navigateToRequests(let e): selectedTab = .items /* + sub-tab from e.subTabIndex */
        case .navigateToChat(let e): path.append(AppRoute.chat(id: e.conversationId))
        }
    }

    private func ensureTabVMsIfNeeded() {
        let isLoggedOut = mainViewModel.uid == nil && mainViewModel.isInitialCheckDone
        if isLoggedOut { homeViewModel = nil; return }    // no data leak between users
        guard mainViewModel.resolvedDestination is AppDestination.Home else { return }
        if homeViewModel == nil { homeViewModel = HomeViewModelWrapper() }
    }
}
```

## iOS — iOSApp.swift (scenePhase → foreground hook)

```swift
@main
struct iOSApp: App {
    @StateObject private var mainVM = MainViewModelWrapper()
    @Environment(\.scenePhase) private var scenePhase
    @State private var didInitialLoad = false

    init() { KoinKt.doInitKoin(config: nil) }

    var body: some Scene {
        WindowGroup {
            AppNavigationView().environmentObject(mainVM)
                .onChange(of: scenePhase) { phase in
                    switch phase {
                    case .active:
                        if !didInitialLoad { mainVM.startSyncs(initialLoad: true); didInitialLoad = true }
                        else { mainVM.willEnterForeground() }   // → onAppForeground()
                    case .inactive, .background: mainVM.didEnterBackground()
                    @unknown default: break
                    }
                }
        }
    }
}
```

## Navigation 3 — Compose Multiplatform shared UI (Q5 option 1, modern)

For shared Compose UI, use Navigation 3: the **backstack is plain state you own** (`NavBackStack`, or your own `SnapshotStateList` of keys), rendered by `NavDisplay` + `entryProvider`. Keys are **serializable `NavKey` objects**, not route strings — no string parsing, args are typed fields. Deep links = `MainViewModel.navigationEvent` mutating the backstack directly.

```kotlin
// Verified <YYYY-MM-DD> — Nav3 multiplatform artifacts are still evolving; verify
// exact artifact names + versions against reference/tech-stack.md sources.
// org.jetbrains.androidx.navigation3:* (CMP) / androidx.navigation3:* : <<VERIFY_LATEST>>

@Serializable data object Home : NavKey
@Serializable data object Login : NavKey
@Serializable data class ItemDetails(val itemId: String) : NavKey
@Serializable data class Chat(val chatId: String, val counterpartyName: String? = null) : NavKey

@Composable
fun AppNav(mainViewModel: MainViewModel = koinInject()) {
    val backStack = rememberNavBackStack(Home)          // state, not a controller
    val navigationEvent by mainViewModel.navigationEvent.collectAsState(initial = null)

    // Auth gating: replace the whole stack when the resolved destination changes
    // (same shell-VM inputs as the split path: uid / isAppReady / isProfileIncomplete).

    // Deep links: manipulate the backstack directly, then consume.
    LaunchedEffect(navigationEvent) {
        navigationEvent?.let { event ->
            when (event) {
                AppNavigationEvent.NavigateToHome -> { backStack.clear(); backStack.add(Home) }
                is AppNavigationEvent.NavigateToDetails -> backStack.add(ItemDetails(event.itemId))
                is AppNavigationEvent.NavigateToChat ->
                    backStack.add(Chat(event.conversationId, event.counterpartyName))
                else -> {}
            }
            mainViewModel.consumeNavigationEvent()
        }
    }

    NavDisplay(
        backStack = backStack,
        onBack = { backStack.removeLastOrNull() },
        entryDecorators = listOf(
            rememberSaveableStateHolderNavEntryDecorator(),
            rememberViewModelStoreNavEntryDecorator(),   // per-entry VM scope — pairs with
        ),                                               // lifecycle-viewmodel (viewmodel.kt.md Option A)
        entryProvider = entryProvider {
            entry<Login> { LoginScreen(/* ... */) }
            entry<Home> { HomeScreen(/* ... */) }
            entry<ItemDetails> { key -> ItemDetailsScreen(itemId = key.itemId) }
            entry<Chat> { key -> ChatScreen(chatId = key.chatId) }
        },
    )
}
```

Nav3 notes:
- Requires viewmodel.kt.md **Option A** (androidx `ViewModel` in commonMain) for `rememberViewModelStoreNavEntryDecorator()` to scope a VM per backstack entry.
- Because the backstack is a `SnapshotStateList`, "popUpTo(0)" is just `backStack.clear()` — the shell VM's destination logic stays identical to the split path.
- Nav3 is **Compose-only**: if iOS is SwiftUI, use the split path above instead.

## Notes

- **Same brain, two bodies.** All routing decisions live in `MainViewModel`; Android translates them to NavController routes, iOS to a `switch` over `resolvedDestination`. Never duplicate auth logic in either UI layer.
- **Pin Android's `startDestination`** to the first resolved destination and don't mount NavHost before bootstrap resolves — otherwise Login renders for one frame under the splash.
- **Deep-link protocol on both platforms:** collect `navigationEvent` → navigate → `consumeNavigationEvent()`. The `null` marker emitted by consume must be ignored by collectors.
- **iOS tab VMs are `@State`, keyed on uid + `isInitialCheckDone`.** Only a sustained logout clears them; transient `resolvedDestination == nil` flickers (foreground revalidation) must keep existing VMs.
- Use a `navigateSafe` extension on Android that no-ops when the destination route doesn't exist or is the current route — protects against double-taps and events firing mid-transition.
- `onEnum(of:)` is SKIE's exhaustive-switch bridge for Kotlin sealed classes; without SKIE you'd chain `if let ... as?` casts.

### places.kt

# Google Places Template (autocomplete + place details)

Address/venue search in KMP shared code. Pairs with `templates/backend/firebase-functions.md` (server) and `templates/backend/callable-client.kt.md` (client pattern).

> **The rule (Core Rule 12):** the Places API key NEVER ships in the client — it is a billed secret. Do NOT use the platform Places SDKs (Android `com.google.android.libraries.places`, iOS `GooglePlaces`) — both require embedding the key in the binary. Proxy through Firebase Callables instead; the key lives in Secret Manager (`defineSecret("PLACES_API_KEY")`). This is the same decision as `templates/api-client.kt.md` Variant B.

Because the transport is a callable, the whole integration is **pure commonMain — no expect/actual needed**. The only platform-specific piece is an optional device-location provider for location bias (see `reference/module-structure.md`, `LocationProvider` expect/actual):

```kotlin
// Only if you bias results by device location:
expect class LocationProvider {
    suspend fun lastKnown(): LatLng?      // null when permission denied / unavailable
}
```

## Domain models

**`shared/src/commonMain/kotlin/<pkg>/domain/model/places/Place.kt`**
```kotlin
data class PlaceSuggestion(
    val placeId: String,
    val primaryText: String,      // "Cafe Rimon"
    val secondaryText: String,    // "Ben Yehuda St 12, Jerusalem"
)

data class PlaceDetails(
    val placeId: String,
    val name: String,
    val address: String,
    val lat: Double,
    val lng: Double,
)

data class LatLng(val lat: Double, val lng: Double)
```

**`shared/src/commonMain/kotlin/<pkg>/domain/model/places/PlacesError.kt`** — implements `Error`, same shape as every `<Feature>Error` (`templates/error-handling.kt.md`).

## Error mapper

**`shared/src/commonMain/kotlin/<pkg>/utils/errorMappers/PlacesErrorMapper.kt`**
```kotlin
enum class PlacesOperation { AUTOCOMPLETE, PLACE_DETAILS, GENERIC }

object PlacesErrorMapper {
    fun toUserMessage(parsed: ParsedError, operation: PlacesOperation = PlacesOperation.GENERIC): String {
        val combined = "${parsed.code?.uppercase()?.replace("-", "_") ?: ""} ${parsed.rawMessage?.uppercase() ?: ""}"
        return when {
            "RESOURCE_EXHAUSTED" in combined -> "Too many searches. Try again in a moment."
            "UNAVAILABLE" in combined -> "Check your network connection and try again."
            "TIMEOUT" in combined -> "Request timed out. Try again."
            else -> when (operation) {
                PlacesOperation.AUTOCOMPLETE -> "Address search failed. Try again."
                PlacesOperation.PLACE_DETAILS -> "Could not load this place. Try again."
                PlacesOperation.GENERIC -> "Something went wrong. Try again."
            }
        }
    }
}
```

## DTOs (client — mirror the callable's return shape)

**`shared/src/commonMain/kotlin/<pkg>/data/remote/dto/places/PlaceDtos.kt`**
```kotlin
@Serializable
data class AutocompleteRequest(
    val query: String,
    val sessionToken: String,           // one token per search session — see Billing note
    val lat: Double? = null,            // optional location bias
    val lng: Double? = null,
)

@Serializable
data class PlaceSuggestionDto(
    val placeId: String = "",
    val primaryText: String = "",
    val secondaryText: String = "",
)

@Serializable
data class AutocompleteResponseDto(val suggestions: List<PlaceSuggestionDto> = emptyList())

@Serializable
data class PlaceDetailsRequest(val placeId: String, val sessionToken: String)

@Serializable
data class PlaceDetailsDto(
    val placeId: String = "",
    val name: String = "",
    val address: String = "",
    val lat: Double = 0.0,
    val lng: Double = 0.0,
)
```

**DTO ↔ domain via extension functions** (Core Rule 9), alongside the DTOs:
```kotlin
fun PlaceSuggestionDto.toDomain(): PlaceSuggestion =
    PlaceSuggestion(placeId = placeId, primaryText = primaryText, secondaryText = secondaryText)

fun PlaceDetailsDto.toDomain(): PlaceDetails =
    PlaceDetails(placeId = placeId, name = name, address = address, lat = lat, lng = lng)
```

## RemoteDataSource (commonMain, callable client)

**`shared/src/commonMain/kotlin/<pkg>/data/remote/datasource/places/PlacesRemoteDataSource.kt`**
```kotlin
interface PlacesRemoteDataSource {
    suspend fun autocomplete(query: String, sessionToken: String, bias: LatLng? = null): Result<List<PlaceSuggestion>, Error>
    suspend fun placeDetails(placeId: String, sessionToken: String): Result<PlaceDetails, Error>
}

class PlacesRemoteDataSourceService(
    private val functions: FirebaseFunctions,
) : PlacesRemoteDataSource {

    private fun toPlacesError(t: Throwable, op: PlacesOperation): PlacesError {
        val parsed = ErrorParser.parse(t)
        platformLogger("PlacesRemote", "${op.name} failed: code=${parsed.code}")
        return PlacesError(
            message = PlacesErrorMapper.toUserMessage(parsed, op),
            debugInfo = DebugErrorInfo(code = parsed.code, rawMessage = parsed.rawMessage),
        )
    }

    override suspend fun autocomplete(query: String, sessionToken: String, bias: LatLng?): Result<List<PlaceSuggestion>, Error> = try {
        val result = functions.httpsCallable("placesAutocomplete")
            .invoke(AutocompleteRequest(query = query, sessionToken = sessionToken, lat = bias?.lat, lng = bias?.lng))
        val dto: AutocompleteResponseDto = result.data()
        Result.Success(dto.suggestions.map { it.toDomain() })
    } catch (e: CancellationException) { throw e }
    catch (t: Throwable) { Result.Failure(toPlacesError(t, PlacesOperation.AUTOCOMPLETE)) }

    override suspend fun placeDetails(placeId: String, sessionToken: String): Result<PlaceDetails, Error> = try {
        val result = functions.httpsCallable("placeDetails")
            .invoke(PlaceDetailsRequest(placeId = placeId, sessionToken = sessionToken))
        val dto: PlaceDetailsDto = result.data()
        Result.Success(dto.toDomain())
    } catch (e: CancellationException) { throw e }
    catch (t: Throwable) { Result.Failure(toPlacesError(t, PlacesOperation.PLACE_DETAILS)) }
}
```

## Server side (Functions, TypeScript — Places API (New) REST)

Thin proxy per `templates/backend/firebase-functions.md` (`withCallable` + zod + rate limit). The key stays server-side in the `X-Goog-Api-Key` header:

```ts
const PLACES_API_KEY = defineSecret("PLACES_API_KEY");

export const placesAutocomplete = withCallable(
  { secrets: [PLACES_API_KEY], schema: autocompleteSchema, rateLimit: { perMinute: 30 } },
  async ({ query, sessionToken, lat, lng }) => {
    const res = await fetch("https://places.googleapis.com/v1/places:autocomplete", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": PLACES_API_KEY.value(),
      },
      body: JSON.stringify({
        input: query,
        sessionToken,
        ...(lat != null && lng != null
          ? { locationBias: { circle: { center: { latitude: lat, longitude: lng }, radius: 20000 } } }
          : {}),
      }),
    });
    if (!res.ok) throw new HttpsError("internal", "PLACES_UPSTREAM_ERROR");
    const body = await res.json();
    // Re-shape to the client DTO — never return the raw provider payload.
    return {
      suggestions: (body.suggestions ?? []).map((s: any) => ({
        placeId: s.placePrediction?.placeId ?? "",
        primaryText: s.placePrediction?.structuredFormat?.mainText?.text ?? "",
        secondaryText: s.placePrediction?.structuredFormat?.secondaryText?.text ?? "",
      })),
    };
  },
);

export const placeDetails = withCallable(
  { secrets: [PLACES_API_KEY], schema: placeDetailsSchema, rateLimit: { perMinute: 30 } },
  async ({ placeId, sessionToken }) => {
    const res = await fetch(
      `https://places.googleapis.com/v1/places/${encodeURIComponent(placeId)}?sessionToken=${encodeURIComponent(sessionToken)}`,
      {
        headers: {
          "X-Goog-Api-Key": PLACES_API_KEY.value(),
          "X-Goog-FieldMask": "id,displayName,formattedAddress,location",
        },
      },
    );
    if (!res.ok) throw new HttpsError("internal", "PLACES_UPSTREAM_ERROR");
    const p = await res.json();
    return {
      placeId: p.id ?? "",
      name: p.displayName?.text ?? "",
      address: p.formattedAddress ?? "",
      lat: p.location?.latitude ?? 0,
      lng: p.location?.longitude ?? 0,
    };
  },
);
```

## Koin

```kotlin
// commonModule
single<PlacesRemoteDataSource> { PlacesRemoteDataSourceService(get()) }
```

Consumed by a use case (`GetPlaceSuggestionsUseCase`) or directly by the feature's repository — no local DB table needed; suggestions are ephemeral (remote-only strategy, `templates/repository/remote-only.kt.md`).

## Notes

- **Billing / session tokens:** generate ONE `sessionToken` (`idGenerator.generateId()`) when the user starts typing, reuse it for every autocomplete keystroke AND the final `placeDetails` call, then discard it. This groups the whole search into one billed session instead of per-keystroke charges.
- **Debounce in the ViewModel** (~300ms) before calling autocomplete — every keystroke is a billable upstream request; the server rate limit is the backstop, not the UX.
- **`X-Goog-FieldMask` is mandatory** on Place Details (New) and controls billing tier — request only the fields you map.
- **Google Maps UI (map views, markers, camera) is out of scope** for this skill — see "Out of Scope" in `SKILL.md`. Map rendering is a platform UI concern (Compose `MapView` interop / SwiftUI `Map`), not shared-module logic.
- Endpoint shapes verified against Places API (New) docs at authoring time — re-verify field names at generation time (`https://developers.google.com/maps/documentation/places/web-service/op-overview`).

### release-config

# Android Release Build — R8 & Play Console Optimization

Prevents the Play Console "App optimization: **Low**" warning (missing optimization/obfuscation/shrinking scores, "upgrade AGP for R8 repackaging" hint). Generate this configuration for every new project — a release build without it ships unminified and scores Low.

## composeApp/build.gradle.kts

```kotlin
android {
    buildTypes {
        release {
            isMinifyEnabled = true          // R8 code shrinking + obfuscation
            isShrinkResources = true        // resource shrinking
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro",
            )
        }
    }
}
```

Rules:
- `proguard-android-optimize.txt` (not the plain variant) — enables R8 optimization passes.
- R8 **full mode** is the default since AGP 8 — do not set `android.enableR8.fullMode=false`.
- AGP `<<VERIFY_LATEST>>` — Play Console's "class repackaging" R8 line requires AGP 9+; staying current is what keeps all four R8 checkmarks green.
- 16 KB page size support: AGP 8.5.1+ packages native libs correctly by default. KMP native frameworks and current NDK-based deps (SqlDelight native driver etc.) are compliant at current versions — surfaced as a green "16KB supported" row in Play Console.

## composeApp/proguard-rules.pro

```proguard
# --- kotlinx-serialization (reflection-free but needs serializer retention) ---
-keepattributes *Annotation*, InnerClasses
-keep,includedescriptorclasses class **$$serializer { *; }
-keepclassmembers class * { *** Companion; }
-keepclasseswithmembers class * { kotlinx.serialization.KSerializer serializer(...); }

# --- Ktor (OkHttp engine) ---
-dontwarn okhttp3.**
-dontwarn org.slf4j.**

# --- Koin: constructor-injected classes resolved reflectively on Android ---
-keepclassmembers class * extends androidx.lifecycle.ViewModel { <init>(...); }
```

- DTOs need no blanket `-keep` — the serializer rules above cover `@Serializable` classes; do NOT add `-keep class <pkg>.** { *; }` (defeats the whole point, and Play scores drop back to Low).
- Firebase (gitlive wraps the Android SDK) and SqlDelight ship consumer rules — no manual rules needed at current versions; only add rules on actual R8 `Missing class` output.
- `shared` module: put library-specific keeps in `shared/consumer-rules.pro` (`consumerProguardFiles("consumer-rules.pro")` in the shared android block) so every consuming app inherits them.

## Verification (release checklist)

1. `./gradlew :composeApp:bundleRelease` — must succeed with R8 (fix `Missing class` warnings via targeted `-keep`/`-dontwarn`, never blanket keeps).
2. Install the release build and smoke-test: serialization round-trip (login/fetch), Firestore listeners, deep links — reflection-adjacent paths break first under R8.
3. After upload, Play Console → App Bundle Explorer → the optimization panel must show: optimization/obfuscation/shrinking **scores present** (not "-"), all R8 settings checked, 16 KB supported. "Low" = minify off or AGP outdated — fix before rollout.

### remote-datasource.kt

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

### hybrid.kt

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

### offline-first.kt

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

### online-first.kt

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

### remote-only.kt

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

### screen.kt

# Compose Screen Template

**Location (Android-only):** `composeApp/src/androidMain/kotlin/<pkg>/presentation/screens/<feat>/<Feature>Screen.kt`

**Compose Multiplatform:** if shipping CMP for iOS, put under `composeApp/src/commonMain/`.

## Template

```kotlin
@Composable
fun <Feature>Screen(
    modifier: Modifier = Modifier,
    viewModel: <Feature>ViewModel = koinViewModel(),
    onNavigateToDetail: (id: String) -> Unit = {},
) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()
    val context = LocalContext.current

    LaunchedEffect(Unit) {
        viewModel.events.collect { msg ->
            Toast.makeText(context, msg, Toast.LENGTH_SHORT).show()
        }
    }

    when (val state = uiState) {
        is <Feature>State.Loading -> LoadingContent(modifier)
        is <Feature>State.Error -> ErrorContent(modifier, state.message, onRetry = {
            viewModel.onEvent(<Feature>Event.Refresh)
        })
        is <Feature>State.Loaded -> <Feature>Content(
            modifier = modifier,
            items = state.items,
            onEvent = viewModel::onEvent,
            onItemClick = onNavigateToDetail,
        )
    }
}

@Composable
private fun <Feature>Content(
    modifier: Modifier,
    items: List<<Entity>>,
    onEvent: (<Feature>Event) -> Unit,
    onItemClick: (String) -> Unit,
) {
    LazyColumn(modifier.fillMaxSize()) {
        items(items, key = { it.id }) { item ->
            <Entity>Row(
                item = item,
                onClick = { onItemClick(item.id) },
                onDelete = { onEvent(<Feature>Event.Delete(item.id)) },
            )
        }
    }
}
```

## SwiftUI (iOS, with SKIE)

```swift
struct <Feature>ScreenView: View {
    @StateObject private var observer = <Feature>Observer()

    var body: some View {
        Group {
            switch observer.state {
            case is <Feature>State.Loading: ProgressView()
            case let s as <Feature>State.Loaded: <Feature>List(items: s.items, vm: observer.vm)
            case let s as <Feature>State.Error: Text(s.message)
            default: EmptyView()
            }
        }
        .task { await observer.start() }
        .onDisappear { observer.vm.clear() }
    }
}

@MainActor
class <Feature>Observer: ObservableObject {
    let vm: <Feature>ViewModel = KoinHelperKt.get<Feature>ViewModel()
    @Published var state: <Feature>State = <Feature>State.Loading()

    func start() async {
        for await s in vm.uiState { state = s as! <Feature>State }
    }
}
```
### session-manager.kt

# SessionManager Template

## Which variant?

| Situation | Choose |
| --- | --- |
| New project (default) | **Variant A — Modern** (one common impl on multiplatform DataStore) |
| iOS must share NSUserDefaults with existing native code / App Groups | Variant B — Legacy |
| Matching an existing codebase with per-platform impls | Variant B — Legacy |

Both variants implement the same common `SessionManager` interface.

## Interface (commonMain — both variants)

**Location:** `shared/src/commonMain/kotlin/<pkg>/data/session/SessionManager.kt`

```kotlin
package org.example.app.data.session

import kotlinx.coroutines.flow.Flow

/** Session/user state: uid, preferences, onboarding hints. FakeSessionManager for tests. */
interface SessionManager {
    suspend fun clearUserData()          // wipe ALL keys on logout

    suspend fun getUid(): String?
    suspend fun setUid(uid: String)
    fun observeUid(): Flow<String?>      // drives MainViewModel auth routing

    suspend fun getUnitsPreference(): String?
    suspend fun setUnitsPreference(units: String)
    fun getUnitsPreferenceFlow(): Flow<String>

    /** Persist mid-flow onboarding progress (JSON snapshot). Cleared on submit success. */
    suspend fun saveOnboardingProgress(payload: String)
    suspend fun getOnboardingProgress(): String?
    suspend fun clearOnboardingProgress()

    /** Local hint that onboarding finished on this device — an optimization hint only;
     *  the remote profile stays the source of truth. Cleared via clearUserData(). */
    suspend fun getOnboardingCompleted(): Boolean
    suspend fun setOnboardingCompleted(value: Boolean)
}
```

---

## Variant A — Modern (recommended): one common impl on multiplatform DataStore

`androidx.datastore:datastore-preferences-core` is KMP-ready: **one** `SessionManagerImpl` in commonMain, `observeUid()` natively reactive on BOTH platforms (no backing-flow mirroring), and expect/actual shrinks to a single function that produces the file path.

**`shared/build.gradle.kts`** (commonMain):
```kotlin
// Verified <YYYY-MM-DD> via https://central.sonatype.com/artifact/androidx.datastore/datastore-preferences-core
commonMain.dependencies {
    implementation("androidx.datastore:datastore-preferences-core:<<VERIFY_LATEST>>")
}
```

**`shared/src/commonMain/kotlin/<pkg>/data/session/CreateDataStore.kt`**
```kotlin
package org.example.app.data.session

import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.PreferenceDataStoreFactory
import androidx.datastore.preferences.core.Preferences
import okio.Path.Companion.toPath

internal const val DATA_STORE_FILE_NAME = "<app>_prefs.preferences_pb"

/** Platform-specific: only the FILE PATH differs. */
expect fun createDataStore(context: Any? = null): DataStore<Preferences>

internal fun createDataStore(producePath: () -> String): DataStore<Preferences> =
    PreferenceDataStoreFactory.createWithPath(produceFile = { producePath().toPath() })
```

**`shared/src/androidMain/.../CreateDataStore.android.kt`**
```kotlin
actual fun createDataStore(context: Any?): DataStore<Preferences> {
    val appContext = context as Context
    return createDataStore {
        appContext.filesDir.resolve(DATA_STORE_FILE_NAME).absolutePath
    }
}
```

**`shared/src/iosMain/.../CreateDataStore.ios.kt`**
```kotlin
@OptIn(ExperimentalForeignApi::class)
actual fun createDataStore(context: Any?): DataStore<Preferences> = createDataStore {
    val documentDirectory: NSURL? = NSFileManager.defaultManager.URLForDirectory(
        directory = NSDocumentDirectory,
        inDomain = NSUserDomainMask,
        appropriateForURL = null,
        create = false,
        error = null,
    )
    requireNotNull(documentDirectory).path + "/$DATA_STORE_FILE_NAME"
}
```

**`shared/src/commonMain/kotlin/<pkg>/data/session/SessionManagerImpl.kt`** (ONE impl for all platforms):
```kotlin
package org.example.app.data.session

class SessionManagerImpl(
    private val dataStore: DataStore<Preferences>,
) : SessionManager {
    private val uidKey = stringPreferencesKey("uid")
    private val unitsKey = stringPreferencesKey("units_preference")
    private val onboardingProgressKey = stringPreferencesKey("onboarding_progress")
    private val onboardingCompletedKey = booleanPreferencesKey("onboarding_completed")

    override suspend fun clearUserData() {
        dataStore.edit { prefs ->
            prefs.remove(uidKey); prefs.remove(unitsKey)
            prefs.remove(onboardingProgressKey); prefs.remove(onboardingCompletedKey)
        }
    }

    override suspend fun getUid(): String? = dataStore.data.first()[uidKey]
    override suspend fun setUid(uid: String) { dataStore.edit { it[uidKey] = uid } }
    override fun observeUid(): Flow<String?> =
        dataStore.data.map { it[uidKey] }      // natively observable on Android AND iOS

    override suspend fun getUnitsPreference(): String? = dataStore.data.first()[unitsKey]
    override suspend fun setUnitsPreference(units: String) { dataStore.edit { it[unitsKey] = units } }
    override fun getUnitsPreferenceFlow(): Flow<String> =
        dataStore.data.map { it[unitsKey] ?: "metric" }

    override suspend fun saveOnboardingProgress(payload: String) { dataStore.edit { it[onboardingProgressKey] = payload } }
    override suspend fun getOnboardingProgress(): String? = dataStore.data.first()[onboardingProgressKey]
    override suspend fun clearOnboardingProgress() { dataStore.edit { it.remove(onboardingProgressKey) } }

    override suspend fun getOnboardingCompleted(): Boolean =
        dataStore.data.first()[onboardingCompletedKey] ?: false
    override suspend fun setOnboardingCompleted(value: Boolean) { dataStore.edit { it[onboardingCompletedKey] = value } }
}
```

**Koin binding (Variant A):**
```kotlin
// androidMain module
single<SessionManager> { SessionManagerImpl(createDataStore(androidContext())) }
// iosMain module
single<SessionManager> { SessionManagerImpl(createDataStore()) }
```

Variant A rules: create the `DataStore` **exactly once** per file (Koin `single` enforces this — a second instance on the same file throws), and there is no backing-flow drift to worry about since reads, writes, and observers all go through the same store.

---

## Variant B — Legacy: per-platform impls

**When to use:** iOS needs NSUserDefaults interop with existing native code or App Groups (shared containers with widgets/extensions read via `NSUserDefaults(suiteName:)`), or you are matching an existing codebase built this way.

**Location:**
- Android impl: `shared/src/androidMain/kotlin/<pkg>/data/session/SessionManager.kt` (`PlatformSessionManager`, Jetpack DataStore)
- iOS impl: `shared/src/iosMain/kotlin/<pkg>/data/session/SessionManager.kt` (`PlatformSessionManager`, NSUserDefaults)

Common **interface** + a per-source-set class with the **same name** (`PlatformSessionManager`), bound in each platform's Koin module — no `expect/actual` needed because only the DI module references the concrete class.

### Android impl (Jetpack DataStore)

```kotlin
package org.example.app.data.session

private val Context.dataStore: DataStore<Preferences> by preferencesDataStore(name = "<app>_prefs")

class PlatformSessionManager(context: Any?) : SessionManager {
    private val context = context as Context
    private val uidKey = stringPreferencesKey("uid")
    private val unitsKey = stringPreferencesKey("units_preference")
    private val onboardingProgressKey = stringPreferencesKey("onboarding_progress")
    private val onboardingCompletedKey = booleanPreferencesKey("onboarding_completed")

    override suspend fun clearUserData() {
        context.dataStore.edit { prefs ->
            prefs.remove(uidKey); prefs.remove(unitsKey)
            prefs.remove(onboardingProgressKey); prefs.remove(onboardingCompletedKey)
        }
    }

    override suspend fun getUid(): String? = context.dataStore.data.first()[uidKey]
    override suspend fun setUid(uid: String) { context.dataStore.edit { it[uidKey] = uid } }
    override fun observeUid(): Flow<String?> =
        context.dataStore.data.map { it[uidKey] }     // DataStore is natively observable

    override suspend fun getUnitsPreference(): String? = context.dataStore.data.first()[unitsKey]
    override suspend fun setUnitsPreference(units: String) { context.dataStore.edit { it[unitsKey] = units } }
    override fun getUnitsPreferenceFlow(): Flow<String> =
        context.dataStore.data.map { it[unitsKey] ?: "metric" }

    override suspend fun saveOnboardingProgress(payload: String) { context.dataStore.edit { it[onboardingProgressKey] = payload } }
    override suspend fun getOnboardingProgress(): String? = context.dataStore.data.first()[onboardingProgressKey]
    override suspend fun clearOnboardingProgress() { context.dataStore.edit { it.remove(onboardingProgressKey) } }

    override suspend fun getOnboardingCompleted(): Boolean =
        context.dataStore.data.first()[onboardingCompletedKey] ?: false
    override suspend fun setOnboardingCompleted(value: Boolean) { context.dataStore.edit { it[onboardingCompletedKey] = value } }
}
```

### iOS impl (NSUserDefaults + backing StateFlow)

NSUserDefaults is not observable from Kotlin, so mirror mutable keys into a `MutableStateFlow` seeded from the stored value.

```kotlin
package org.example.app.data.session

import platform.Foundation.NSUserDefaults

class PlatformSessionManager(context: Any?) : SessionManager {
    private val defaults = NSUserDefaults.standardUserDefaults

    private val uidKey = "uid"
    private val unitsKey = "units"
    private val onboardingProgressKey = "onboarding_progress"
    private val onboardingCompletedKey = "onboarding_completed"

    // Backing flows: every write MUST go through setUid/setUnitsPreference so the flow stays in sync.
    private val _uidFlow = MutableStateFlow<String?>(defaults.stringForKey(uidKey))
    private val _unitsFlow = MutableStateFlow(defaults.stringForKey(unitsKey) ?: "metric")

    override fun observeUid(): Flow<String?> = _uidFlow.asStateFlow()
    override suspend fun getUid(): String? = _uidFlow.value
    override suspend fun setUid(uid: String) {
        defaults.setObject(uid, forKey = uidKey)
        _uidFlow.value = uid
    }

    override suspend fun clearUserData() {
        defaults.removeObjectForKey(uidKey); defaults.removeObjectForKey(unitsKey)
        defaults.removeObjectForKey(onboardingProgressKey); defaults.removeObjectForKey(onboardingCompletedKey)
        _uidFlow.value = null                 // triggers MainViewModel logout routing
    }

    override suspend fun getUnitsPreference(): String? = defaults.stringForKey(unitsKey) ?: "metric"
    override suspend fun setUnitsPreference(units: String) {
        defaults.setObject(units, forKey = unitsKey)
        _unitsFlow.value = units
    }
    override fun getUnitsPreferenceFlow(): Flow<String> = _unitsFlow.asStateFlow()

    override suspend fun saveOnboardingProgress(payload: String) { defaults.setObject(payload, forKey = onboardingProgressKey) }
    override suspend fun getOnboardingProgress(): String? = defaults.stringForKey(onboardingProgressKey)
    override suspend fun clearOnboardingProgress() { defaults.removeObjectForKey(onboardingProgressKey) }

    override suspend fun getOnboardingCompleted(): Boolean = defaults.boolForKey(onboardingCompletedKey)
    override suspend fun setOnboardingCompleted(value: Boolean) { defaults.setBool(value, forKey = onboardingCompletedKey) }
}
```

### Koin binding (Variant B, per-platform module)

```kotlin
// androidMain
single<SessionManager> { PlatformSessionManager(androidContext()) }
// iosMain
single<SessionManager> { PlatformSessionManager(null) }
```

## Security note

Plain DataStore / NSUserDefaults are **unencrypted** and fine ONLY for non-secrets: uid, display preferences, onboarding hints, last location. They must **never** hold:

- auth tokens / refresh tokens
- API keys or client secrets
- anything that grants access on its own

Store those in the **iOS Keychain** (`kSecClass` items, or a KMP wrapper library) and on Android in **EncryptedSharedPreferences** or a **Keystore-backed encrypted DataStore**. If you use Firebase Auth (gitlive), the SDK already persists tokens in platform-secure storage — persist only the uid yourself and treat it as a routing hint, not a credential.

## Notes

- **Transient per-session caches** (e.g. one-time display codes keyed by id) can live as in-memory `mutableMapOf` inside the impl — they die with the process, which is the desired lifetime.
- **`clearUserData()` must remove every key** it ever writes, and in Variant B on iOS also reset the backing flows — forgetting a key leaks state into the next account on the same device.
- In Variant B on iOS, `getUid()` reads the flow, not `defaults`, so reads and observers can never disagree. Variant A gets this for free — there is only one store.
- `observeUid()` is the single source of auth routing — login flows call `setUid(...)`, logout calls `clearUserData()`, and `MainViewModel` reacts (see `templates/main-viewmodel.kt.md`).

### sqldelight.kt

# SqlDelight Template

**Location of `.sq` files:** `shared/src/commonMain/sqldelight/<pkg>/<entity>.sq`

## Plugin Setup

`shared/build.gradle.kts`:
```kotlin
plugins {
    alias(libs.plugins.sqldelight) // version <<VERIFY_LATEST>>
}

sqldelight {
    databases {
        create("<Pkg>Database") {
            packageName.set("<pkg>")
        }
    }
}
```

## `.sq` File (offline-first with sync state)

**`shared/src/commonMain/sqldelight/<pkg>/<entity>.sq`**
```sql
CREATE TABLE <Entity>Entity (
    id TEXT NOT NULL PRIMARY KEY,
    ownerId TEXT NOT NULL,
    name TEXT NOT NULL,
    createdAt INTEGER NOT NULL,
    -- Required by the sync manager's last-write-wins conflict rule
    -- (templates/sync-manager.kt.md, shouldOverwriteLocalWithRemote).
    updatedAt INTEGER NOT NULL DEFAULT 0,
    sync_state TEXT NOT NULL DEFAULT 'SYNCED',
    pending_op_id TEXT,
    pending_error TEXT,
    rollback_name TEXT
);

CREATE INDEX <entity>_ownerId ON <Entity>Entity(ownerId);
CREATE INDEX <entity>_syncState ON <Entity>Entity(sync_state);

observeByOwner:
SELECT * FROM <Entity>Entity
WHERE ownerId = ? AND sync_state != 'PENDING_DELETE'
ORDER BY createdAt DESC;

getById:
SELECT * FROM <Entity>Entity WHERE id = ? LIMIT 1;

getAllOnce:
SELECT * FROM <Entity>Entity;

observePendingSync:
SELECT * FROM <Entity>Entity
WHERE sync_state != 'SYNCED'
ORDER BY createdAt ASC;

insertPendingCreate:
INSERT OR REPLACE INTO <Entity>Entity(id, ownerId, name, createdAt, updatedAt, sync_state, pending_op_id)
VALUES (?, ?, ?, ?, ?, 'PENDING_CREATE', ?);

-- Copy current mutable columns aside BEFORE markPendingUpdate, so a failed
-- remote write can restore them.
snapshotForRollback:
UPDATE <Entity>Entity SET rollback_name = name WHERE id = ?;

markPendingUpdate:
UPDATE <Entity>Entity SET name = ?, updatedAt = ?, sync_state = 'PENDING_UPDATE', pending_op_id = ?
WHERE id = ?;

markPendingDelete:
UPDATE <Entity>Entity SET sync_state = 'PENDING_DELETE' WHERE id = ?;

markSynced:
UPDATE <Entity>Entity SET sync_state = 'SYNCED', pending_op_id = NULL, pending_error = NULL,
    rollback_name = NULL
WHERE id = ?;

rollbackPendingCreate:
DELETE FROM <Entity>Entity WHERE pending_op_id = ? AND sync_state = 'PENDING_CREATE';

-- Restore snapshot taken by snapshotForRollback; row goes back to SYNCED.
revertUpdate:
UPDATE <Entity>Entity
SET name = COALESCE(rollback_name, name),
    sync_state = 'SYNCED', pending_op_id = NULL, rollback_name = NULL
WHERE id = ?;

-- Un-hide a row whose remote delete failed.
revertDelete:
UPDATE <Entity>Entity SET sync_state = 'SYNCED'
WHERE id = ? AND sync_state = 'PENDING_DELETE';

deleteFinalized:
DELETE FROM <Entity>Entity WHERE id = ?;

-- CRITICAL: MUST skip rows whose sync_state is PENDING_*. Without the
-- NOT EXISTS guard, a remote snapshot arriving between an optimistic local
-- write and its upload overwrites the user's un-synced edit = DATA LOSS.
upsertSyncedOnly:
INSERT OR REPLACE INTO <Entity>Entity(id, ownerId, name, createdAt, updatedAt, sync_state)
SELECT ?, ?, ?, ?, ?, 'SYNCED'
WHERE NOT EXISTS (
    SELECT 1 FROM <Entity>Entity
    WHERE id = ? AND sync_state IN ('PENDING_CREATE', 'PENDING_UPDATE', 'PENDING_DELETE')
);
```

## DAO Wrapper

Method names match `templates/repository/offline-first.kt.md` and `templates/sync-manager.kt.md` exactly.

**`shared/src/commonMain/kotlin/<pkg>/data/local/dao/<Entity>Dao.kt`**
```kotlin
// SqlDelight names the generated queries class after the .sq FILE, not the
// table: <entity>.sq → <Entity>Queries (database property: <entity>Queries).
class <Entity>Dao(private val queries: <Entity>Queries) {

    fun observeByOwner(ownerId: String): Flow<List<<Entity>>> =
        queries.observeByOwner(ownerId).asFlow().mapToList(Dispatchers.Default)
            .map { rows -> rows.map { it.toDomain() } }

    fun observePendingSync(): Flow<List<<Entity>>> =
        queries.observePendingSync().asFlow().mapToList(Dispatchers.Default)
            .map { rows -> rows.map { it.toDomain() } }

    suspend fun getById(id: String): <Entity>? =
        queries.getById(id).executeAsOneOrNull()?.toDomain()

    suspend fun getAllOnce(): List<<Entity>> =
        queries.getAllOnce().executeAsList().map { it.toDomain() }

    fun insertPendingCreate(entity: <Entity>, opId: String) =
        queries.insertPendingCreate(entity.id, entity.ownerId, entity.name, entity.createdAt, entity.updatedAt, opId)

    fun snapshotForRollback(id: String) = queries.snapshotForRollback(id)

    fun markPendingUpdate(entity: <Entity>, opId: String) =
        queries.markPendingUpdate(entity.name, entity.updatedAt, opId, entity.id)

    fun markPendingDelete(id: String) = queries.markPendingDelete(id)
    fun markSynced(id: String) = queries.markSynced(id)

    fun rollbackPendingCreate(opId: String) = queries.rollbackPendingCreate(opId)
    fun revertUpdate(id: String) = queries.revertUpdate(id)
    fun revertDelete(id: String) = queries.revertDelete(id)
    fun deleteFinalized(id: String) = queries.deleteFinalized(id)

    // Call inside transaction { } from the repository / sync manager.
    // PENDING_* rows are skipped by the query itself (see upsertSyncedOnly).
    fun upsertSyncedOnly(entities: List<<Entity>>) = entities.forEach { e ->
        queries.upsertSyncedOnly(e.id, e.ownerId, e.name, e.createdAt, e.updatedAt, e.id)
    }

    fun transaction(block: () -> Unit) = queries.transaction { block() }
}
```

## DatabaseDriverFactory (expect/actual)

**Common:**
```kotlin
expect class DatabaseDriverFactory {
    fun createDriver(): SqlDriver
}
```

**Android:**
```kotlin
actual class DatabaseDriverFactory(private val context: Context) {
    actual fun createDriver(): SqlDriver =
        AndroidSqliteDriver(<Pkg>Database.Schema, context, "<dbname>.db")
}
```

**iOS (simple):**
```kotlin
actual class DatabaseDriverFactory {
    actual fun createDriver(): SqlDriver =
        NativeSqliteDriver(<Pkg>Database.Schema, "<dbname>.db")
}
```

**iOS (with explicit migration support):** use this variant once you ship `.sqm` migrations — it wires `schema.migrate` into the native driver's upgrade callback:
```kotlin
import app.cash.sqldelight.driver.native.NativeSqliteDriver
import app.cash.sqldelight.driver.native.wrapConnection
import co.touchlab.sqliter.DatabaseConfiguration

actual class DatabaseDriverFactory {
    actual fun createDriver(): SqlDriver {
        val schema = <Pkg>Database.Schema
        val configuration = DatabaseConfiguration(
            name = "<dbname>.db",
            version = schema.version.toInt(),
            create = { connection ->
                wrapConnection(connection) { schema.create(it) }
            },
            upgrade = { connection, oldVersion, newVersion ->
                wrapConnection(connection) {
                    schema.migrate(it, oldVersion.toLong(), newVersion.toLong())
                }
            },
        )
        return NativeSqliteDriver(configuration)
    }
}
```
`co.touchlab.sqliter` ships transitively with the SqlDelight native driver — no extra dependency to declare.

## Migrations

Add `<oldVersion>.sqm` alongside `.sq`:
```sql
-- 1.sqm  (migrate from version 1 to 2)
ALTER TABLE <Entity>Entity ADD COLUMN extraField TEXT;
```

## Room-KMP Alternative

If choosing Room instead of SqlDelight:
- Verify Room KMP stable status against AndroidX Room release notes before adopting.
- Use `@Entity`, `@Dao`, `@Database` annotations. KSP plugin required.
- `DatabaseDriverFactory` not needed — Room handles via `Room.databaseBuilder` (Android) / native paths (iOS — check current Room KMP docs).
- Pattern of DAO + Repository unchanged; only underlying engine differs.
### sync-manager.kt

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

### usecase.kt

# UseCase Template

**Location:** `shared/src/commonMain/kotlin/<pkg>/domain/usecase/<feat>/<Verb><Entity>UseCase.kt`

**Rules:**
- One file per use case.
- `operator fun invoke(...)` is the only public method.
- Suspend if I/O bound; pure if synchronous.
- Return `Result<T, Error>` — never throw.
- Depend on repository interface, never on impl.

## Simple wrapper (most common)

```kotlin
package <pkg>.domain.usecase.<feat>

import <pkg>.core.Result
import <pkg>.core.Error
import <pkg>.domain.model.<Entity>
import <pkg>.domain.repository.<Entity>Repository

class Get<Entity>UseCase(
    private val repository: <Entity>Repository,
) {
    suspend operator fun invoke(id: String): Result<<Entity>, Error> =
        repository.getById(id)
}
```

## Flow-returning

```kotlin
class Observe<Entities>UseCase(
    private val repository: <Entity>Repository,
) {
    operator fun invoke(): Flow<Result<List<<Entity>>, Error>> =
        repository.observeAll()
}
```

## With validation / multi-step

Use cases live in the **domain** layer — they must not depend on data-layer types like `SessionManager`. Declare a domain-owned port and let the data layer implement it:

**`shared/src/commonMain/kotlin/<pkg>/domain/session/SessionProvider.kt`**
```kotlin
interface SessionProvider {
    suspend fun getUid(): String?
}
```
Have the data-layer `SessionManager` implement `SessionProvider`, and bind in Koin: `single<SessionProvider> { get<SessionManager>() }`.

```kotlin
class Create<Entity>UseCase(
    private val repository: <Entity>Repository,
    private val session: SessionProvider,   // domain-owned interface, NOT data-layer SessionManager
    private val idGenerator: IdGenerator,
) {
    // Return Result<<Entity>, Error> (the repository's error bound), NOT
    // Result<<Entity>, <Entity>Error>: Result is covariant in E, so the
    // repository's Result<<Entity>, Error> does not narrow to the subtype.
    suspend operator fun invoke(input: <Entity>Input): Result<<Entity>, Error> {
        val userId = session.getUid()
            ?: return Result.Failure(<Entity>Error(message = "Not signed in"))
        if (input.name.isBlank()) {
            return Result.Failure(<Entity>Error(message = "Name required"))
        }
        val entity = <Entity>(
            id = idGenerator.generateId(),
            ownerId = userId,
            name = input.name,
        )
        return repository.create(entity)
    }
}
```

**Alternative:** skip `SessionProvider` and take `ownerId: String` as an `invoke` parameter, letting the caller resolve it. Either keeps the domain layer free of data-layer imports.

**Error messages:** "Not signed in" / "Name required" are *authored* user-facing validation messages — that's fine (error-handling rule 8). What a use case must **never** do is surface `Throwable.message`; exception → user-message conversion happens only in the data layer via `ErrorParser` + `<Entity>ErrorMapper` (see `templates/error-handling.kt.md`).
### viewmodel.kt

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

## Checklists

### modify-feature

# Modify Feature Checklist

For ANY change to an existing feature — bugfix, new behavior, refactor that alters contracts. Never hand-edit a feature without updating its spec.

## Phase 0 — Read the spec first
- [ ] Open `.claude/docs/<feature>/spec.md` — this is the source of truth for intended behavior
- [ ] No spec exists? STOP: write one first from the current behavior (`templates/feature-spec.md`), commit it, then proceed
- [ ] Confirm the requested change against Goals / Non-goals — if it contradicts a Non-goal or a Design Decision, surface that to the developer before coding

## Phase 1 — Update the spec
- [ ] Add/edit the affected GIVEN/WHEN/THEN requirements
- [ ] New tradeoff taken? Add a row to the Design Decisions table (Decision | Rationale | Rejected alternatives)
- [ ] Bump **Version** (patch = clarification, minor = new requirement, major = changed/removed behavior)
- [ ] Update **Modified** date, add a **Changelog** entry

## Phase 2 — Make the change in code
- [ ] Follow the layer order: domain → data → features → presentation (same as `checklists/new-feature.md`)
- [ ] Schema change? Add a `.sqm` migration (`templates/sqldelight.kt.md`) — never edit the `.sq` table in place without one
- [ ] New operation? Extend the feature's `<Feature>Operation` enum + error mapper messages
- [ ] Contract change on repository/use case? Update every caller — including iOS Swift wrappers

## Phase 3 — Verify
- [ ] Each changed requirement has a passing test that exercises its GIVEN/WHEN/THEN
- [ ] Build Android + iOS — no errors
- [ ] Run the Red Flags list from `checklists/new-feature.md`

## Phase 4 — Commit
- [ ] Spec update and code change land in the SAME commit/PR
- [ ] Commit message references the spec version (e.g. `matches: allow rename (spec 1.2.0)`)

## Red Flags — STOP
- Code change with no spec diff in the same PR → drift; go back to Phase 1
- Spec says "Non-goal" but the change implements it → decision needed by the developer, not the agent
- Version bumped but no changelog entry (or vice versa) → fix before commit

### new-feature

# New Feature Checklist (end-to-end)

Feature name `<feat>`, entity `<Entity>`.

> **Parallel option:** if the harness supports subagents, Phases 2/3/5 (+ tests) can run as concurrent lanes after Phase 1 — see `reference/parallel-agents.md`. Phases 0–1 and 4–6 stay serial either way.

## Phase 0 — Confirm strategy
- [ ] Same data strategy as rest of project? Document if different.

## Phase 0b — Write the spec (before any code)
- [ ] Write `spec.md` to `.claude/docs/<feat>/spec.md` using `templates/feature-spec.md` (Goals / Non-goals, Design Decisions table, GIVEN/WHEN/THEN requirements)
- [ ] Version starts at 1.0.0, status Draft; flip to Approved once the developer signs off
- [ ] Later modifications to this feature go through `checklists/modify-feature.md` — never hand-edit code without a spec update

## Phase 1 — Domain (pure)
- [ ] `domain/model/<feat>/<Entity>.kt` — data class + enums + `SyncState` and `updatedAt: Long` fields if offline-first (conflict rule + sync_state columns need them)
- [ ] `domain/model/<feat>/<Feature>Error.kt` — implements `Error`
- [ ] `domain/repository/<Entity>Repository.kt` — interface
- [ ] `domain/usecase/<feat>/` — one file per UseCase

## Phase 2 — Data
- [ ] If using local DB:
  - [ ] `sqldelight/<pkg>/<entity>.sq` — table + queries
  - [ ] `data/local/dao/<Entity>Dao.kt`
  - [ ] Rebuild project to generate query classes
- [ ] `data/remote/dto/<Entity>Dto.kt` — `@Serializable` DTO + `toDomain()` / `toDto()`
- [ ] `data/remote/datasource/<feat>/<Entity>RemoteDataSource.kt` — interface
- [ ] `data/remote/datasource/<feat>/<Entity>RemoteDataSourceService.kt` — impl
- [ ] `data/repository/<Entity>RepositoryImpl.kt` — chosen strategy template
- [ ] `utils/errorMappers/<Feature>ErrorMapper.kt` + `<Feature>Operation` enum

## Phase 3 — Features
- [ ] `features/<feat>/<Feature>State.kt` — sealed class
- [ ] `features/<feat>/<Feature>Event.kt` — sealed interface
- [ ] `features/<feat>/<Feature>UseCases.kt` — data class bundle
- [ ] `features/<feat>/<Feature>ViewModel.kt` — extends ViewModel base chosen in STEP 0 Q3b (androidx `ViewModel` modern / `BaseViewModel` legacy — `templates/viewmodel.kt.md`)

## Phase 4 — DI
- [ ] Add to `commonModule`:
  - [ ] DAO (if local)
  - [ ] RemoteDataSource
  - [ ] Repository
  - [ ] Each UseCase
  - [ ] UseCases bundle
  - [ ] ViewModel as `factory`

## Phase 5 — Presentation
- [ ] `composeApp/.../presentation/screens/<feat>/<Feature>Screen.kt`
- [ ] Register navigation route
- [ ] iOS SwiftUI wrapper view

## Phase 6 — Verification
- [ ] Unit test at least one UseCase (mock repository)
- [ ] Build Android — no errors, screen renders
- [ ] Build iOS — no errors, screen renders
- [ ] Offline-first only: test airplane mode create → re-enable → verify sync
- [ ] Verify error path: force remote failure → user sees error toast, rollback happens

## Red Flags Before Merge
- [ ] No Firebase/Android/iOS imports in `domain/`
- [ ] No business logic in `@Composable`
- [ ] Feature ViewModel `factory` not `single`
- [ ] No hardcoded secrets — via BuildKonfig
- [ ] Result type used, no thrown exceptions in domain
- [ ] `CancellationException` re-thrown in all catch blocks
- [ ] DTO ↔ Domain mappers exist; raw DTOs not in features layer
### new-project

# New KMP Project Checklist

## Phase 0 — Decisions (ask user)
- [ ] Data strategy: offline-first / online-first / hybrid / remote-only
- [ ] Local DB: SqlDelight / Room-KMP / none
- [ ] iOS interop: SKIE / plain framework
- [ ] Backend: Firebase (gitlive) / custom REST / both / none
- [ ] UI: Compose Multiplatform / Compose (Android) + SwiftUI (iOS)
- [ ] Optional integrations: Cloudinary? Stripe? Gemini? RevenueCat?

## Phase 1 — Project Scaffolding
- [ ] Create root `build.gradle.kts` with plugins `apply false`
- [ ] Create `settings.gradle.kts` with `pluginManagement` + version catalog
- [ ] Create `gradle/libs.versions.toml` — verify EACH version vs official source
- [ ] Create `local.properties` (gitignored) for secrets
- [ ] `.gitignore` covering `local.properties`, `build/`, `.gradle/`, `*.xcodeproj/xcuserdata/`
- [ ] Configure `shared/build.gradle.kts`:
  - [ ] KMP targets: `androidTarget()`, `iosX64()`, `iosArm64()`, `iosSimulatorArm64()`
  - [ ] iOS framework config
  - [ ] Source set dependencies
  - [ ] Plugins: kotlin multiplatform, serialization, sqldelight (if chosen), skie (if chosen), buildkonfig (if needed)
  - [ ] SKIE plugin block + BuildKonfig block (local.properties → buildConfigField) — copy snippets from `reference/tech-stack.md` (versions `<<VERIFY_LATEST>>`, non-secret config only in BuildKonfig)
- [ ] Configure `composeApp/build.gradle.kts` (Android UI module)
- [ ] Configure `iosApp/` Xcode project

## Phase 2 — Core Infrastructure
- [ ] Create package structure under `shared/src/commonMain/kotlin/<pkg>/`
- [ ] Create `core/Result.kt` + `core/Error.kt` + `core/DebugErrorInfo.kt`
- [ ] Create `data/remote/error/ParsedError.kt` + `ErrorParser.kt`
- [ ] ViewModel base per Q3b: androidx `lifecycle-viewmodel` in commonMain (modern, just add dependency) OR create `features/BaseViewModel.kt` (expect + 2 actuals, legacy) — `templates/viewmodel.kt.md`
- [ ] Create `data/session/SessionManager.kt` interface
- [ ] Create `data/session/KeyValueStorage.kt` (expect + 2 actuals)
- [ ] Create `data/session/SessionManagerImpl.kt`
- [ ] Create `features/main/MainViewModel.kt` shell VM
- [ ] Create `features/main/AppNavigationEvent.kt` sealed interface
- [ ] Create `features/main/LoggedOutReason.kt` enum
- [ ] Create `di/AppModule.kt`:
  - [ ] `initKoin()`, `commonModule`, `coroutineModule`, `expect val platformModule`
  - [ ] Android + iOS actual platformModule files
- [ ] Set up Ktor client factory + register engines in platform modules
- [ ] If SqlDelight: empty `.sq` file, DB class, `DatabaseDriverFactory` expect/actual
- [ ] If Firebase: `google-services` plugin, `GoogleService-Info.plist`, `google-services.json`, init in Application/AppDelegate
- [ ] Android: `Screen` sealed class + `AppNavigation` composable + lifecycle hook to `onAppForeground()`
- [ ] iOS: `MainObserver` + `RootView` with state-driven switch + `.onChange(scenePhase)` hook

## Phase 2b — Backend (if Firebase Functions chosen)
- [ ] Scaffold `functions/` (package.json, tsconfig, deploy.sh, `withCallable` + rateLimit middleware, schemas/) per `templates/backend/firebase-functions.md`
- [ ] Decide per operation: direct Firestore vs callable ("Callable vs direct Firestore" table in `templates/backend/firebase-functions.md`)
- [ ] Client-side callable pattern (`httpsCallable(...).invoke(payload).data<Dto>()` → ErrorParser → Result) per `templates/backend/callable-client.kt.md`
- [ ] External APIs: pick direct-Ktor vs Functions-proxy per `templates/api-client.kt.md` (secret keys NEVER in client)
- [ ] If image uploads: signed CDN flow per `templates/backend/image-upload.md`
- [ ] If AI features: LLM proxy + local SqlDelight prediction cache (+ optional RAG) per `templates/backend/ai-proxy.md`
- [ ] All third-party secrets in Secret Manager via `defineSecret`; deploy.sh pre-flight checks them

## Phase 3 — Smoke Feature
- [ ] Scaffold ONE feature end-to-end using `checklists/new-feature.md`
- [ ] Verify Android build runs, feature renders
- [ ] Verify iOS build runs, feature renders

## Phase 4 — Hardening
- [ ] BuildKonfig configured for secrets, accessed via `BuildKonfig.X`
- [ ] Logging: pick logger (Kermit / Napier / platformLogger expect/actual)
- [ ] CI: GitHub Actions — build + test both targets
- [ ] Pre-commit hooks (optional): ktlint, detekt

## Phase 5 — Release Readiness (Android)
- [ ] Release build type: `isMinifyEnabled = true` + `isShrinkResources = true` + `proguard-android-optimize.txt` per `templates/release-config.md`
- [ ] `proguard-rules.pro` with the stack's keep rules (serialization/Ktor/Koin) — no blanket keeps
- [ ] `shared/consumer-rules.pro` wired via `consumerProguardFiles`
- [ ] AGP current (cross-check `reference/tech-stack.md` compatibility matrix) — old AGP costs Play Console R8 checkmarks
- [ ] `./gradlew :composeApp:bundleRelease` passes; release build smoke-tested (serialization, Firestore listeners, deep links)
- [ ] After first Play upload: App Bundle Explorer optimization panel shows scores (not "-") and all R8 settings green
