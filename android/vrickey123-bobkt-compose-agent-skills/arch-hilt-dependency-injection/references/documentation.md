# Hilt Dependency Injection (Architecture / Infrastructure)

Hilt is an `androidx` library built on Dagger that provides compile-time dependency injection with Android lifecycle scopes. By using standard constructor injection, the dependency graph validates each class instance and app layers at build time without runtime reflection (see [Return Zero Dependency Injection](https://returnzero.dev/study/mobile/concepts/dependency-injection)).

---

## Component Overview

| Attribute | Specification |
| :--- | :--- |
| **Layer & Scope** | Dependency Injection (`:core:*`, `:feature:*-data`, `:app`) |
| **Primary API** | `@Module`, `@InstallIn`, `@Provides`, `@Binds`, `@HiltViewModel` |
| **Key Collaborators** | `Application`, `MainActivity`, ViewModels, Repositories |

---

## Public API

| Annotation / Directive | Target | Scope / Component | Description |
| :--- | :--- | :--- | :--- |
| `@HiltAndroidApp` | `Application` class | Root Component | Triggers Hilt code generation for `SingletonComponent`. |
| `@AndroidEntryPoint` | `Activity`, `Fragment` | Lifecycle Owner | Generates dependency injection glue for Android platform classes. |
| `@HiltViewModel` | `ViewModel` class | `ViewModelComponent` | Configures ViewModel for constructor injection via `hiltViewModel()`. |
| `@InstallIn` | `@Module` class | Target Component | Declares the Hilt component lifecycle that houses the module bindings. |
| `@Binds` | Abstract function | Component Scope | Binds interface type to its concrete implementation with zero codegen overhead. |
| `@Provides` | Concrete function | Component Scope | Builds external dependencies (Room, Retrofit, OkHttp) requiring factory configuration. |

---

## Data Models & Schema

### Hilt Component Hierarchy & Scopes (`DI Hierarchy`)
*Component lifecycles mapped to Android framework boundaries.*

| Component | Injected Scope | Created At | Destroyed At | Collaborators |
| :--- | :--- | :--- | :--- | :--- |
| `SingletonComponent` | `@Singleton` | `Application.onCreate()` | Application process termination | `OkHttpClient`, `AppDatabase`, Repositories |
| `ActivityRetainedComponent` | `@ActivityRetainedScoped` | `Activity.onCreate()` (first) | Activity final finish (survives rotation) | Retained state holders |
| `ViewModelComponent` | `@ViewModelScoped` | ViewModel instantiation | ViewModel `onCleared()` | `FooListViewModel`, UseCases |
| `ActivityComponent` | `@ActivityScoped` | `Activity.onCreate()` | `Activity.onDestroy()` | UI adapters, Dialogs |

---

## Code Example

```kotlin
@Module
@InstallIn(SingletonComponent::class)
abstract class FooItemsRepositoryHiltModule {

    @Binds
    @Singleton
    abstract fun bindFooItemsRepository(
        impl: OfflineFirstFooItemsRepository
    ): FooItemsRepository
}
```

---

## Architectural Rules & Guardrails

### 1. Domain Layer Purity (Zero Hilt Imports)
Domain UseCases should use standard JSR-330 `@Inject constructor(...)` without importing Android Hilt classes. Domain modules compile cleanly with all Hilt annotations stripped.

### 2. Prefer `@Binds` over `@Provides` for Interfaces
When binding an interface (`FooItemsRepository`) to its implementation (`OfflineFirstFooItemsRepository`), always use abstract `@Binds` methods in an abstract module. `@Binds` generates less bytecode and delegates directly to constructor factories.

### 3. External Library Objects require `@Provides`
Classes that cannot be constructor-annotated (Retrofit, Room databases, OkHttp) must be created via `@Provides` methods installed in `SingletonComponent`.

---

## Anti-Patterns & Pitfalls

| Anti-Pattern | Why It Fails | Canonical Remediation |
| :--- | :--- | :--- |
| **Field Injection in Domain or ViewModels** | Bypasses constructor validation; prevents easy instantiation in plain JVM unit tests. | Strictly use constructor injection (`@Inject constructor(...)`). |
| **Using `@Provides` for Constructor-Constructible Classes** | Generates redundant factory classes and slows down KSP build times. | Use `@Binds` with abstract methods. |
| **Scoping Transient UseCases as `@Singleton`** | Retains use case state in memory permanently, risking memory leaks. | Leave UseCases unscoped or annotate with `@Reusable`. |
| **Missing `@InstallIn` on `@Module`** | Triggers Dagger compilation error: `[Dagger/MissingBinding]`. | Always declare `@InstallIn(SingletonComponent::class)` on modules. |

---

## Implementation Patterns & Templates
- [AndroidEntryPointTemplate_MainActivity.md](../assets/AndroidEntryPointTemplate_MainActivity.md)
- [AppAndroidEntryPointTemplate_MainActivity.md](../assets/AppAndroidEntryPointTemplate_MainActivity.md)
- [CoroutinesHiltModuleTemplate.md](../assets/CoroutinesHiltModuleTemplate.md) - Qualified CoroutineDispatcher providers in `:core:concurrency`.
- [DatabaseHiltModuleTemplate.md](../assets/DatabaseHiltModuleTemplate.md)
- [FooItemsRepositoryHiltModuleTemplate.md](../assets/FooItemsRepositoryHiltModuleTemplate.md)
- [FooDetailHiltModuleTemplate.md](../assets/FooDetailHiltModuleTemplate.md)
- [HiltViewModelTemplate_FeatureViewModel.md](../assets/HiltViewModelTemplate_FeatureViewModel.md)
- [NetworkHiltModuleTemplate.md](../assets/NetworkHiltModuleTemplate.md)

---

## References
- [documentation.md](../../arch-mobile-system-design/references/documentation.md)
- [documentation.md](../../data-repository/references/documentation.md)
- [documentation.md](../../core-network/references/documentation.md)

---

## Documentation Web Links
- https://returnzero.dev/study/mobile/concepts/dependency-injection#hilt-the-2025-era-default
- https://developer.android.com/training/dependency-injection/hilt-android

---

## Dependencies
- `com.google.dagger:hilt-android`
- `com.google.dagger:hilt-compiler`
- `androidx.hilt:hilt-navigation-compose`