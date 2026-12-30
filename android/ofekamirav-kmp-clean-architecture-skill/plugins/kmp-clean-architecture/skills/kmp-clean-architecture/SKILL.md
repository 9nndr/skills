---
name: kmp-clean-architecture
description: Use when starting a Kotlin Multiplatform (KMP/KMM) project, scaffolding a shared module with Clean Architecture, adding a feature (repository + usecase + viewmodel + screen) to KMP shared module, wiring Koin DI across commonMain/androidMain/iosMain, setting up SqlDelight or Room-KMP, integrating the Ktor client + Firebase (gitlive) + SKIE in KMP shared code, wiring Firebase Cloud Functions callables or external API proxies (image upload, AI/LLM), building a shell/root ViewModel for auth + sync + navigation gating, designing cross-platform navigation between Android Compose and iOS SwiftUI, implementing SessionManager, deciding between offline-first / online-first / hybrid data strategies in KMP, building MVI-style ViewModels (StateFlow state + sealed events), setting up Compose Multiplatform with Navigation 3, or writing expect/actual platform abstractions.
---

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