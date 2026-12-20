# UseCase (Domain)

A `UseCase` is a lightweight, pure Kotlin class that contains the business logic, validation, and data transformations consumed by a `ViewModel`. By abstracting these to `UseCases`, `ViewModels` remain focused purely on state reduction and UI events. Additionally, `UseCases` can be verified with rapid, zero-framework JVM unit tests (see [Return Zero Domain Boundary](https://returnzero.dev/study/mobile/design/android-app-template#dd1)).

---

## Component Overview

| Attribute | Specification |
| :--- | :--- |
| **Layer & Scope** | Domain Layer (`:feature:foo-list-api`, `:feature:foo-detail-api`) |
| **Primary API** | `ObserveFooItemsUseCase`, `ObserveFooItemStaleWhileRevalidateUseCase`, `PerformFooActionUseCase`, `RefreshFooItemsUseCase`, `RefreshFooDetailUseCase` |
| **Key Collaborators** | `FooItemsRepository`, `FooDetailRepository` |

---

## Public API

| UseCase / Operator | Parameters | Return Type | Concurrency / Dispatcher | Description |
| :--- | :--- | :--- | :--- | :--- |
| `ObserveFooItemsUseCase.invoke()` | None | `Flow<Result<List<FooItem>, DataError.Local>>` | Cold `Flow` | Observes real-time item list from `FooItemsRepository`. |
| `ObserveFooItemStaleWhileRevalidateUseCase.invoke()` | `itemId: String, isOnline: Boolean` | `Flow<Result<FooItem, DataError.Local>>` | Cold `Flow` | Executes stale-while-revalidate caching and refresh strategy. |
| `GetFooItemDetailUseCase.invoke()` | `itemId: String` | `Flow<Result<FooItemDetail, DataError.Local>>` | Cold `Flow` | Combines item observer and comment observer into composite presentation model (Pattern 1). |
| `RefreshFooItemsUseCase.invoke()` | None | `Result<Unit, DataError.Network>` | `suspend` | Triggers list data refresh from `FooItemsRepository` (Option 1). |
| `RefreshFooDetailUseCase.invoke()` | `itemId: String` | `Result<Unit, DataError.Network>` | `suspend` | Triggers full-content detail data refresh from `FooDetailRepository` (Option 1). |
| `PerformFooActionUseCase.invoke()` | `itemId: String, kind: FooActionKind, payload: String? = null` | `Result<Unit, DataError.Network>` | `suspend` | Validates domain invariants and delegates optimistic execution to `FooItemsRepository`. |

---

## Data Models & Schema

### Domain Models Consumed / Produced

| Model Name | Role | Package | Key Fields | Description |
| :--- | :--- | :--- | :--- | :--- |
| `FooItemDetail` | Presentation Model | `com.example.fooapp.feature.foo_detail.api.model` | `item: FooItem`, `comments: List<Comment>` | Composite detail container returned by `GetFooItemDetailUseCase` (Pattern 1). |
| `FooDetail` | Dedicated Domain Model | `com.example.fooapp.feature.foo_detail.api.model` | `id`, `title`, `content`, `counters`, `actions` | Full-content detail entity returned by `RefreshFooDetailUseCase` (Pattern 2). |
| `DetailInsetItem` | Inset Hierarchy | `com.example.fooapp.feature.foo_detail.api.model` | `Paragraph`, `Image`, `Video`, `Header`, `Quote` | Polymorphic editorial blocks forming `FooDetail.content`. |
| `FooActionKind` | Domain Enum | `com.example.fooapp.feature.foo_list.api.model` | `LIKE`, `UNLIKE`, `COMMENT`, `SHARE`, `BOOKMARK` | Action kind discriminator passed to `PerformFooActionUseCase`. |
| `FooItem` | Domain Entity | `com.example.fooapp.feature.foo_list.api.model` | `id`, `title`, `imageUrl`, `counters`, `actions` | Core business model. |

---

## Code Example

```kotlin
class ObserveFooItemsUseCase @Inject constructor(
    private val fooItemsRepository: FooItemsRepository
) {
    operator fun invoke(): Flow<Result<List<FooItem>, DataError.Local>> =
        fooItemsRepository.observeItems()
}
```

---

## Architectural Rules & Guardrails

### 1. Domain Layer Purity (Zero Android Platform Imports)
The Domain tier must contain **zero Android platform imports** (`android.*`, `androidx.*`). UseCases, value objects, and domain models must remain 100% pure Kotlin. This guarantees that all business logic can be unit-tested in plain JVM tests in `<10ms` without Robolectric or emulator overhead.

### 2. Dedicated UseCases for Divergent Reads
Every distinct way to query or transform read data (e.g. `ObserveFooItemsUseCase`, `ObserveFooItemStaleWhileRevalidateUseCase`, `GetFooItemDetailUseCase`) requires its own dedicated UseCase class.

### 3. Unified Mutation Action Pipeline (`PerformFooActionUseCase`)
Mutations share the same atomic outbox execution pipeline:
1. Open local database transaction
2. Apply local optimistic update
3. Queue outbox row in SQLite
4. Wake the background dispatcher (`kick()`)

Rather than creating dozens of near-identical classes (`LikeUseCase`, `UnlikeUseCase`, `BookmarkUseCase`), use a single `PerformFooActionUseCase` with a `when(kind)` branch.

### 4. No Passthrough / Proxy Classes
If a `UseCase` is merely a 1-line pass-through delegating directly to a repository without adding validation, combination, or business transformation, delete it. ViewModels can consume the `Repository` directly for simple operations.

---

## Anti-Patterns & Pitfalls

| Anti-Pattern | Why It Fails | Canonical Remediation |
| :--- | :--- | :--- |
| **Android Imports in Domain** | Breaks plain JVM unit testing; couples business rules to Android OS runtime. | Strip all `android.*` and `androidx.*` packages; keep Domain 100% pure Kotlin. |
| **Separate UseCase Per Mutation** | Class explosion (`LikeItemUseCase`, `UnlikeItemUseCase`, `BookmarkItemUseCase`); duplicates pipeline. | Unify mutation actions under `PerformFooActionUseCase` with `FooActionKind` enum. |
| **UseCase as 1-Line Passthrough** | Boilerplate noise with zero architectural value. | Delete passthrough UseCases; allow ViewModel to observe Repository directly. |
| **Direct SQLite / Room Access in UseCase** | Bypasses repository cache orchestration and leaks persistence details. | Delegate all mutations and queries through `FooItemsRepository`. |

---

## Implementation Patterns & Templates
- [ObserveFooItemsUseCaseTemplate.md](../assets/ObserveFooItemsUseCaseTemplate.md)
- [ObserveFooItemStaleWhileRevalidateUseCaseTemplate.md](../assets/ObserveFooItemStaleWhileRevalidateUseCaseTemplate.md)
- [PerformFooActionUseCaseTemplate.md](../assets/PerformFooActionUseCaseTemplate.md)
- [GetFooItemDetailUseCaseTemplate.md](../assets/GetFooItemDetailUseCaseTemplate.md)
- [RefreshFooItemsUseCaseTemplate.md](../assets/RefreshFooItemsUseCaseTemplate.md)
- [ObserveFooDetailUseCaseTemplate.md](../assets/ObserveFooDetailUseCaseTemplate.md)
- [RefreshFooDetailUseCaseTemplate.md](../assets/RefreshFooDetailUseCaseTemplate.md)

---

## Related References & Skills
- [data-repository/references/documentation.md](../../data-repository/references/documentation.md)
- [data-model/references/documentation.md](../../data-model/references/documentation.md)
- [ui-viewmodel/references/documentation.md](../../ui-viewmodel/references/documentation.md)

---

## Documentation Web Links
- https://returnzero.dev/study/mobile/design/android-app-template#dd1
- https://developer.android.com/topic/architecture/domain-layer

---

## Dependencies
- `javax.inject:javax.inject`
- `org.jetbrains.kotlinx:kotlinx-coroutines-core`
