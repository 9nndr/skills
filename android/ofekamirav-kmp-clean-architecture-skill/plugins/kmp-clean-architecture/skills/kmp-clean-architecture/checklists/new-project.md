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