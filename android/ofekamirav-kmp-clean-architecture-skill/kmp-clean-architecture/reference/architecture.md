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