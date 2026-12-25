---
name: dependency-injection
description: Registering and resolving dependencies with get_it and injectable (injectable_generator + build_runner) — which annotation fits which class, named instances, third-party objects in a module, async pre-resolved singletons, regeneration, and where the locator may be called. Use when adding a service, repository, data source, use case or Cubit, or fixing a "not registered" or stale generated-config error.
---

# Dependency injection (get_it + injectable)

## Look first

Find the DI folder (usually `lib/core/di/`): the `configureDependencies()` entry, the generated
config file, and the `@module` class that registers third-party objects.

## Annotations

| Class | Annotation |
|---|---|
| Use case, per-screen ViewModel | `@injectable` (new instance each time) |
| Repository / data source implementation | `@LazySingleton(as: TheInterface)` |
| Cubit shared across screens | `@lazySingleton` |
| Third-party object (HTTP client, preferences, database, Firebase, device/package info) | a getter in the `@module` class |
| Two instances of one type | `@Named('…')` on both the registration and the constructor parameter |
| Needs `await` before use (preferences, database, package info) | `@preResolve` in the module |

## Regenerate after every change

```bash
dart run build_runner build --delete-conflicting-outputs
```

Also after **deleting** or renaming an annotated class — otherwise the generated file imports a
missing file and nothing compiles.

## Where the locator may be called

- In pages, only inside `BlocProvider(create:)` / `BlocProvider.value(value:)`.
- In app start-up code and entry points.
- Nowhere else: widgets and ViewModels get dependencies through constructors.

## Tests

Build classes directly with mocks; don't depend on the real locator.

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
