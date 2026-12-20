---
name: arch-hilt-dependency-injection
description: Compile-time dependency injection using Dagger-Hilt across multi-module Android projects with interface @Binds and qualified dispatchers.
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-09-15'
  keywords:
  - Dagger Hilt
  - Dependency Injection
  - SingletonComponent
  - ViewModelScoped
  - Multi-Module DI
---

# Architecture: Hilt Dependency Injection

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| `SingletonComponent` | Top-level Hilt component hosting long-lived singletons (DB, OkHttp, Repositories). |
| `@Binds` Interface Binding | Zero-overhead abstract module binding interface to concrete implementation. |
| Qualified Dispatchers | `@IoDispatcher`, `@DefaultDispatcher` annotations enabling test double swapping. |
| `ViewModelComponent` | Component retaining dependencies for `@HiltViewModel` across screen rotations. |

## Core Rules & Guardrails
1. **Compile-Time Boundary Independence**: Domain and Data layers must compile if Hilt annotations are stripped.
2. **Interface Binding via `@Binds`**: Bind implementations to interfaces in abstract `@Module` classes.
3. **Injectable Dispatchers**: Never hardcode `Dispatchers.IO`; inject qualified `@IoDispatcher`.
4. **Scope Discipline**: Limit `@Singleton` strictly to shared stateful singletons (Database, Client, Repositories).
5. **Pattern 1 Default**: Default to `FooItemsRepositoryHiltModuleTemplate.md`; use `FooDetailHiltModuleTemplate.md` only when requested.

## Code Templates & Assets
- [DatabaseHiltModuleTemplate.md](assets/DatabaseHiltModuleTemplate.md): Room database and DAO provider module.
- [FooItemsRepositoryHiltModuleTemplate.md](assets/FooItemsRepositoryHiltModuleTemplate.md): Single source of truth repository @Binds module.
- [FooDetailHiltModuleTemplate.md](assets/FooDetailHiltModuleTemplate.md): Pattern 2 dedicated detail repository @Binds module.
- [CoroutinesHiltModuleTemplate.md](assets/CoroutinesHiltModuleTemplate.md): Qualified CoroutineDispatcher providers in `:core:concurrency`.
- [AndroidEntryPointTemplate_MainActivity.md](assets/AndroidEntryPointTemplate_MainActivity.md): Single-activity Hilt AndroidEntryPoint hosting root AppNav.
- [AppAndroidEntryPointTemplate_MainActivity.md](assets/AppAndroidEntryPointTemplate_MainActivity.md): App-level entry point Activity hosting AppNav.

## References
- [Hilt Architecture Documentation](references/documentation.md)
- [Dagger Hilt Official Guide](https://developer.android.com/training/dependency-injection/hilt-android)

## Trigger Phrases
- "Dagger Hilt", "@Binds repository", "SingletonComponent"
- "@IoDispatcher", "Hilt multi-module DI", "@HiltViewModel"
