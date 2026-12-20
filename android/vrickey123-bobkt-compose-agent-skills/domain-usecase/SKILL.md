---
name: domain-usecase
description: Thin, single-responsibility Kotlin UseCases (interactors) encapsulating business validation and repository orchestration in pure Kotlin (-api).
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-09-15'
  keywords:
  - UseCase
  - Interactor
  - Clean Architecture
  - Business Rules
  - Pure Kotlin
---

# Domain: Single-Responsibility UseCases

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| `operator fun invoke` | Single entry point function making the UseCase callable like a function invocation. |
| `ObserveFooItemsUseCase` | Interactor providing real-time observation stream of item lists. |
| `ObserveFooItemStaleWhileRevalidateUseCase` | Interactor executing stale-while-revalidate caching and refresh strategy. |
| `PerformFooActionUseCase` | Interactor validating user input (e.g. blank comment) and delegating mutations. |
| `RefreshFooItemsUseCase` | Pattern 1 interactor triggering list data refresh from repository. |
| `RefreshFooDetailUseCase` | Pattern 2 dedicated interactor triggering full-content detail data refresh. |

## Core Rules & Guardrails
1. **Zero Android Imports**: The domain layer must remain pure JVM Kotlin (`android.*` is strictly forbidden).
2. **Single Responsibility**: Each UseCase represents exactly one business action via `operator fun invoke`.
3. **No Direct SQLite/DAO Access**: All persistence is mediated through abstract repository interfaces in `-api`.
4. **Thin Orchestration**: Limit logic to parameter validation and repository orchestration; avoid fat logic.
5. **Pattern 1 Default**: Default to `RefreshFooItemsUseCaseTemplate.md`; use `Pattern 2` (`RefreshFooDetailUseCaseTemplate.md`) only when requested.
6. **Domain UseCase Mapping Isolation**: UseCases must never import or map Network DTOs (`Network*`) or Room Entities (`*Entity`). All data mapping happens exclusively inside the Data layer (Repository).

## Code Templates & Assets
- [ObserveFooItemsUseCaseTemplate.md](assets/ObserveFooItemsUseCaseTemplate.md): Real-time item list stream observer.
- [ObserveFooItemStaleWhileRevalidateUseCaseTemplate.md](assets/ObserveFooItemStaleWhileRevalidateUseCaseTemplate.md): Stale-while-revalidate observation & refresh strategy.
- [PerformFooActionUseCaseTemplate.md](assets/PerformFooActionUseCaseTemplate.md): Optimistic action validation and dispatch.
- [GetFooItemDetailUseCaseTemplate.md](assets/GetFooItemDetailUseCaseTemplate.md): Pattern 1 composite detail stream combiner.
- [RefreshFooItemsUseCaseTemplate.md](assets/RefreshFooItemsUseCaseTemplate.md): Pattern 1 list data refresh interactor.
- [ObserveFooDetailUseCaseTemplate.md](assets/ObserveFooDetailUseCaseTemplate.md): Pattern 2 dedicated full-content detail stream observer.
- [RefreshFooDetailUseCaseTemplate.md](assets/RefreshFooDetailUseCaseTemplate.md): Pattern 2 dedicated full-content detail refresh interactor.

## References
- [Domain Layer Documentation](references/documentation.md)
- [Return Zero Deep Dive 01: Domain Boundary](https://returnzero.dev/study/mobile/design/android-app-template#dd1)

## Trigger Phrases
- "PerformFooActionUseCase", "ObserveFooItemsUseCase", "operator fun invoke"
- "domain UseCase", "pure Kotlin interactor", "business rule validation"
