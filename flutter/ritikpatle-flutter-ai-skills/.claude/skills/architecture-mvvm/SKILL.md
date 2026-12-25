---
name: architecture-mvvm
description: Structuring a Flutter app as MVVM on clean layers (data, domain, presentation) with a feature-first folder layout — what each layer does, what may import what, errors as Either/Failure (fpdart), nullable DTOs mapped to entities, and when code belongs in a shared folder. Use when adding a feature, screen, repository, use case or model, moving files, or reviewing a change for MVVM correctness.
---

# Architecture: MVVM on clean layers

## Look first

1. Open one complete existing feature under `lib/features/` and copy its shape.
2. Find the shared building blocks in `lib/core/` (error types, failure mapper, use-case base
   class, JSON helpers) and use them instead of writing new ones.

## The flow

`View (widget) → ViewModel (Cubit) → UseCase → Repository → DataSource`

| Layer | Does | Never |
|---|---|---|
| View | shows state, forwards user actions | HTTP, storage, business rules, service lookups |
| ViewModel | holds screen state, calls use cases, returns values for one-off actions | uses `BuildContext` or a service locator |
| UseCase | one action via `call()`, returns `Future<Either<Failure, T>>` | knows about Flutter |
| Repository | interface in `domain/`, implementation in `data/`; maps DTOs → entities, errors → `Failure` | returns raw JSON or DTOs |
| DataSource | talks to one thing (API, SQLite, preferences, Remote Config); returns DTOs | catches errors to hide them |

## Folder layout per feature (only the folders it needs)

```
features/<feature>/
  data/          datasources/  models/  repositories/
  domain/        entities/  repositories/  usecases/
  presentation/  pages/  widgets/  view_models/  shimmers/  sheets_n_dialogs/
```

- `pages/`: routed pages and their main stateful content. `widgets/`: every other widget, public.
- `sheets_n_dialogs/`: one widget per dialog/sheet with a static `show(context, …)`.
- One public class per file; a `sealed` state family stays in one file (Dart requires it).
- Data source: interface in `<name>_data_source.dart`, each implementation in its own file
  (`network_…`, `mock_…`, `firebase_…`, `…_impl`).

## Shared code

- `features/shared/` only for things **two or more** features use (entities, widgets, small
  shared ViewModels). Don't move something there on a guess.
- `core/` for infrastructure (network, storage, DI, theme, routing, utils) — never feature logic.

## Allowed vs not

| Allowed | Not allowed |
|---|---|
| A page opening another feature's page | Importing another feature's `data/` layer |
| A ViewModel reusing another feature's use case | IO or platform calls inside widgets |
| Cross-cutting features (e.g. ads) used everywhere | `domain/` importing Flutter, HTTP clients or `data/` |

How features stay independent as the app grows (dependency direction, how features talk, shared
and core boundaries): `modular-architecture`. One owner for every piece of state, data and
config: `single-source-of-truth`.

## Data rules

- **DTO fields are all nullable**; parsing never throws on a missing or wrong-typed value.
  `toEntity()` applies defaults, so entities are non-null and safe.
- Repositories wrap every call in `try/catch` and return `Left(mapError(e))`.
- `Failure` carries only server-provided text; the View shows its own localized message otherwise.
  Full rule for keeping technical detail out of the UI and in crash reporting instead:
  `networking-api`.

## New feature checklist

1. Entity → repository interface → use case.
2. DTO → data source(s) → repository implementation.
3. ViewModel + state → page → widgets.
4. Register for DI and regenerate (see `dependency-injection`).
5. Tests after it works (see `testing`); update the README's structure section.

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
