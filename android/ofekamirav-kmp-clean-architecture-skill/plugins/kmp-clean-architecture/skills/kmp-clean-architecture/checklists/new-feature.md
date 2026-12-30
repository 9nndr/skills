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