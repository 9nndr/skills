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
