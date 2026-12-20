# ComponentName (LayerName)
Brief 1-2 sentence description of the component's single responsibility and architectural purpose.

---

## Component Overview

| Attribute | Specification |
| :--- | :--- |
| **Architectural Layer** | UI / Domain / Data / Local Storage / Network / Infrastructure |
| **Component Name** | `ExampleComponent` |
| **Package / Module** | `com.example.fooapp.feature.item` (`:feature:item` or `:core:database`) |
| **Android Imports** | **No** (Pure Kotlin) / **Yes** (`androidx.compose.*`, `androidx.room.*`) |
| **Hilt Injection Scope** | `@Singleton` / `@ViewModelScoped` / `@ActivityRetainedScoped` / Unscoped |
| **Key Collaborators** | `FooItemEntityDao`, `RemoteDataSource`, `OutboxDispatcher` |

---

## Public API

| Function / Property | Parameters | Return Type | Concurrency / Dispatcher | Description |
| :--- | :--- | :--- | :--- | :--- |
| `observeItems()` | None | `Flow<List<Item>>` | Cold `Flow` | Emits reactive updates from L2 Room cache. |
| `refresh()` | `cursor: String? = null` | `Unit` | `suspend` (`Dispatchers.IO`) | Fetches remote page and updates cache in one atomic transaction. |
| `performAction()` | `itemId: String, kind: ActionKind` | `Unit` | `suspend` (`Dispatchers.IO`) | Executes optimistic mutation and inserts Outbox row. |

---

## Data Models & Schema

### `<ModelName>` (`<Role: Wire Model | Room Entity | Domain Model | UI State>`)
*Brief description of the model's lifecycle, persistence boundary, and serialization.*

| Field | Kotlin Type | Required / Nullable | Default Value | Description |
| :--- | :--- | :--- | :--- | :--- |
| `id` | `String` | Required | — | Unique entity identifier (UUID or server slug). |
| `createdAt` | `Instant` | Required | — | UTC creation timestamp. |
| `payload` | `String?` | Nullable | `null` | Optional serialized metadata or request body. |
| `counters` | `Counters` | Required | `Counters()` | Aggregate counts (likes, comments, views). |

---

## Code Example

```kotlin
interface ExampleComponent {
    fun observeItems(): Flow<List<Item>>
    suspend fun refresh(cursor: String? = null)
    suspend fun performAction(itemId: String, kind: ActionKind)
}
```

---

## Architectural Rules & Guardrails

### 1. Invariant / Rule Name
* Detailed explanation of the architectural rule, performance constraints (<16ms frame budget, <100ms cold start), or single-source-of-truth invariants.

### 2. Concurrency & Threading Policy
* Main-safety guarantees, dispatchers (`Dispatchers.IO`, `Dispatchers.Default`), and cancellation handling.

---

## Anti-Patterns & Pitfalls

| Anti-Pattern | Why It Fails | Canonical Remediation |
| :--- | :--- | :--- |
| **Leaking Android Platform Imports** | Breaks fast JVM unit tests and couples business logic to Android SDK. | Keep Domain and Models pure Kotlin; inject platform abstractions. |
| **Bypassing Local Cache on Reads** | Causes UI state flicker and breaks offline-first guarantees. | Route network responses to database; UI only observes database Flow. |
| **Positional Pagination** | Causes duplicate and skipped items during feed updates. | Use opaque server-minted cursor tokens (`ItemRemoteKeyEntity`). |

---

## Code Templates
- [ExampleComponentTemplate.md](../assets/ExampleComponentTemplate.md)

---

## Related References & Skills
- [data-repository/references/documentation.md](../../data-repository/references/documentation.md)
- [core-database-item-dao/references/documentation.md](../../core-database-item-dao/references/documentation.md)

---

## Documentation Web Links
- https://returnzero.dev/study/mobile/design/android-app-template
- https://developer.android.com/topic/architecture

---

## Dependencies
- `androidx.room:room-runtime`
- `androidx.room:room-ktx`