---
name: modular-architecture
description: Keeping a Flutter app modular, loosely coupled and ready to grow — features as independent modules with a small public surface, one-way dependencies (features → shared → core), no cycles, features talking through routes, use cases, interfaces and app-wide streams instead of each other's internals, a single composition root for wiring, adding or removing a feature without touching others, feature flags, and checks that stop coupling from creeping back. Use when adding a feature, connecting two features, moving code into shared or core, reviewing a change for coupling, or when a change in one area keeps breaking another.
---

# Modular architecture and low coupling

## Look first

Map how the app is put together today:

1. List the features under `lib/features/` and, for each, which other features it imports
   (`grep -rn "features/<other>/" lib/features/<feature>/`).
2. Find the composition root: the app root, DI setup, route table and any app-wide streams.
3. Note what lives in `features/shared/` and `core/`, and who uses it.

Fix new coupling to match the rules below; leave existing structure alone unless the task is about
it.

## Modules and their surface

- **Each feature is a module**: its own `data/`, `domain/`, `presentation/`, registered in DI and
  reachable through routes.
- **Public surface, kept small:** its pages (opened by route or constructor), its use cases and
  domain entities when another feature genuinely needs them. **Private:** its data layer, DTOs,
  ViewModels and widgets.
- **A feature works on its own**: delete or disable any other feature and it still compiles (apart
  from navigation entries pointing at the removed one).

## Dependency direction

```
features/<a>   features/<b>        (never import each other's data/ or view_models/)
      \             /
     features/shared               (only what 2+ features use)
            |
          core                     (infrastructure: network, storage, DI, theme, routing, utils)
```

- Dependencies point **down only**. `core` never imports a feature; `shared` never imports a
  feature. The only place that knows every feature is the composition root (app root, DI, routes).
- Inside a feature: `presentation → domain ← data`. `domain` imports neither Flutter nor `data/`.
- **No cycles** between features. If A needs B and B needs A, the shared part belongs lower down
  (a shared entity, a core service or an interface).

## How features talk to each other

| Need | Do | Don't |
|---|---|---|
| Open another feature's screen | a route name / link action, or its page's public constructor | build its widgets or ViewModels yourself |
| Use another feature's data or action | its **use case** (or an interface in `shared`/`core` that it implements) | import its repository, data source or DTOs |
| React to something that happened elsewhere (signed out, item saved, language changed) | an app-wide stream or Cubit in `core`/`shared` that both sides know | one feature calling into another's ViewModel |
| Share a model | a shared entity, only once a second feature needs it | a shared DTO, or coupling two models that only look alike |

## Shared and core stay lean

- `core` is infrastructure only — no feature logic, no feature names.
- `shared` holds what two or more features use **today**. When only one feature uses something
  again, move it back.
- No "utils" dumping grounds and no god services that know every feature; split by responsibility.
- No shared mutable singletons holding feature state; state has one owner (see
  `single-source-of-truth`), exposed through a Cubit or stream.

## Built to grow

- **Adding a feature** touches its own folder plus the composition root (route, DI, a menu entry) —
  nothing else. If it needs edits inside other features, the boundary is wrong.
- **Removing a feature** is deleting its folder and its registrations.
- **Switching a feature off** is a remote config flag read in one place, with the entry points
  hidden — not `if` checks scattered through other features.
- Register dependencies lazily so unused features cost nothing at start-up.
- Interfaces at the boundaries that may change (payments, analytics, storage, a third-party SDK),
  so an implementation can be swapped without touching callers.
- Split features into separate packages (pub workspaces or similar) only when build times or team
  size call for it; the rules above make that a move, not a rewrite.

## Keeping it that way

- Review every new import that crosses a feature boundary: is it a route, a use case, a shared
  entity or a core service? Anything else needs a reason.
- Add a small check (a test or CI script) that fails when a feature imports another feature's
  `data/`, `presentation/view_models/` or DTOs, or when `core`/`shared` imports a feature.
- Prefer a little duplication over the wrong shared abstraction; extract once the second real use
  appears.

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
