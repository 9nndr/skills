---
name: feature
description: Scaffold a complete vertical feature slice in a Flutter app — data, domain, presentation, state, routing, stories, and tests — following the project's existing conventions. Use when adding a new feature or screen to an app, or when asked to set up the structure for one.
allowed-tools: Bash, Read, Grep, Glob, Edit, Write
---

# feature — a vertical slice that compiles, tests, and catalogues on first run

The gate: **the scaffold analyzes clean, its test passes, and its stories render — immediately, before
any real logic is written.** A scaffold that needs fixing before it runs isn't a scaffold.

## When this applies

- "Add a <X> feature/screen."
- Setting up the structure for work about to begin.

## Copy the project, not the template

Before writing anything, read an **existing feature** in this repo end to end. Match its file naming,
folder layout, barrel conventions, error handling, DI registration, and test style.

A structurally "better" slice that looks foreign next to the other seven is worse than a consistent
one. If you think the existing convention is wrong, say so once — then follow it.

## Shape (feature-first default; defer to the project)

```
lib/features/<feature>/
├── data/
│   ├── <feature>_remote_source.dart
│   ├── dtos/<x>_dto.dart              # + fromJson/toJson, generated
│   └── <feature>_repository_impl.dart
├── domain/
│   ├── entities/<x>.dart              # pure Dart, no Flutter
│   ├── <feature>_repository.dart      # the interface data implements
│   └── usecases/<verb>_<noun>.dart    # only where it earns its keep
└── presentation/
    ├── <feature>_screen.dart
    ├── widgets/<x>.dart
    ├── widgets/<x>.stories.dart       # or @UseCase — Gate 1
    └── <feature>_controller.dart      # provider / bloc, per the profile
test/features/<feature>/...            # mirror the lib structure exactly
```

**Skip the layers that don't earn their place.** A settings toggle does not need a use-case class, a
DTO, and a repository interface. Ceremony that exists only to match a diagram is cost with no
benefit — scale the structure to the feature.

## Steps

1. Read the profile + an existing feature.
2. Domain first — entities and the repository interface. Pure Dart, no Flutter import.
3. Data — DTOs with codegen, source, repository impl. Map DTO → entity at the boundary so transport
   shapes never leak inward.
4. Presentation — controller/bloc per the profile, then screen and widgets.
5. Wire routing and DI the way the project already does it.
6. **Stories for every widget** (Gate 1) with real states, not `Default` only.
7. Tests: domain unit tests, controller/bloc tests, widget test for the screen.
8. Codegen: `dart run build_runner build --delete-conflicting-outputs`.
9. Run every gate.

## Verification gate

```bash
dart analyze                                                   # Gate 0
dart run ${CLAUDE_PLUGIN_ROOT}/skills/architecture/scripts/check_layers.dart lib
flutter test                                                   # Gates 1 + 4
```

All green **on the scaffold itself**, before feature logic goes in. Report:

```
Feature: order_tracking       12 files, mirroring features/checkout
Gate 0  PASS  analyze clean
Layers  PASS  0 violations
Gate 1  PASS  3 widgets, 9 scenarios, 18 goldens, a11y matchers pass
Gate 4  PASS  7 tests (4 domain, 2 controller, 1 widget)

Stubbed for you to fill in: OrderTrackingRemoteSource.fetch() returns a fixture.
```
