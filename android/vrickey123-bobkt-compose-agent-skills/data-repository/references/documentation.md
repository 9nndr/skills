# Repository (Data)

The `FooItemsRepository` is the single source of truth that coordinates whether data is returned from local storage (L1 StateFlow in-memory cache, L2 Room database, durable outbox) and fetched from the network remote data source. Layers above it ``FooItemsRepository` only observe pure Kotlin `Flow` streams and never know whether an item was served from memory, SQLite, or network.

---

## Component Overview

| Attribute | Specification |
| :--- | :--- |
| **Layer & Scope** | Data Layer (`:feature:*-data`, `:feature:*-api`) |
| **Primary API** | `FooItemsRepository`, `FooDetailRepository` |
| **Key Collaborators** | `FooItemEntityDao`, `FooDetailEntityDao`, `OutboxActionDao`, `RemoteDataSource`, `OutboxDispatcher` |

---

## Public API

| Function / Property | Parameters | Return Type | Concurrency / Dispatcher | Description |
| :--- | :--- | :--- | :--- | :--- |
| `observeItems()` | None | `Flow<Result<List<FooItem>, DataError.Local>>` | Cold `Flow` (`Dispatchers.IO`) | Emits real-time reactive list of items mirrored from Room L2 database. |
| `observeItem()` | `itemId: String` | `Flow<Result<FooItem, DataError.Local>>` | Cold `Flow` (`Dispatchers.IO`) | Emits updates for a single entity by ID (`NOT_FOUND` if missing). |
| `observeComments()` | `itemId: String` | `Flow<Result<List<Comment>, DataError.Local>>` | Cold `Flow` (`Dispatchers.IO`) | Emits reactive comment stream for the specified item. |
| `observeDetail()` | `itemId: String` | `Flow<Result<FooDetail, DataError.Local>>` | Cold `Flow` (`Dispatchers.IO`) | Emits real-time full-content detail domain model with insets from `details` table (Pattern 2). |
| `refresh()` | None | `Result<Unit, DataError.Network>` | `suspend` (`Dispatchers.IO`) | Fetches head page from network via `safeNetworkCall`, replaces head in Room, and rehydrates cache. |
| `refreshDetail()` | `itemId: String` | `Result<Unit, DataError.Network>` | `suspend` (`Dispatchers.IO`) | Fetches authoritative full-content detail from network and upserts into `details` table (Pattern 2). |
| `performAction()` | `itemId: String, kind: FooActionKind, payload: String? = null` | `Result<Unit, DataError.Network>` | `suspend` (`Dispatchers.IO`) | Atomically mutates L2 cache, inserts outbox row, and triggers `outboxDispatcher.kick()` in <16ms. |

---

## Data Models & Schema

### Data Layer Schema Transformations (`Three-Model Layout`)

| Model | Layer | Package | Persistence / Wire | Description |
| :--- | :--- | :--- | :--- | :--- |
| `NetworkItem` | Network | `com.example.fooapp.core.network.model` | JSON over HTTP | Server API wire contract as shipped today. |
| `ItemEntity` | Local Storage | `com.example.fooapp.core.database.model` | SQLite Table (`items`) | Normalized schema surviving migrations with indexing on `createdAt`. |
| `FooItem` | Domain | `com.example.fooapp.feature.foo_list.api.model` | In-Memory Immutable | Clean domain model consumed by ViewModels and Compose UI. |

---

## Code Example

```kotlin
package com.example.fooapp.feature.foo_list.api.repository

interface FooItemsRepository {
    fun observeItems(): Flow<Result<List<FooItem>, DataError.Local>>
    fun observeItem(itemId: String): Flow<Result<FooItem, DataError.Local>>
    fun observeComments(itemId: String): Flow<Result<List<Comment>, DataError.Local>>
    suspend fun refresh(): Result<Unit, DataError.Network>
    suspend fun performAction(itemId: String, kind: FooActionKind, payload: String? = null): Result<Unit, DataError.Network>
}
```

---

## Architectural Rules & Guardrails

### 1. L1 In-Memory StateFlow (`<100ms` Cold Start)
The in-memory L1 cache is a zero-latency layer on top of the Room SQLite database. Callers access the in-memory cache directly, which compared to directly accessing a SQLite database has a positive impact on UI frame performance (a call to the database every time would lead to slow round trips).` Local database (L2) emissions automatically update the in-memory state as underlying records change so that L1 is up to date (capped at `Runtime.maxMemory() / 8`).

### 2. Room Items L2 Flow (`200MB` Bounded SQLite Cache)
L2 provides durability across process death. All network responses must be written to L2 Room database first; the UI never observes network responses directly. L2 is bounded to 200MB with LRU eviction and cleared on logout.

### 3. Atomic Optimistic Writes (`<16ms` Frame Budget)
Mutations execute within `appDatabase.withTransaction`:
1. Optimistically update `ItemEntity` in SQLite (e.g. `toggleLike`).
2. Insert durable `OutboxActionEntity` with state `PENDING`.
3. Room Flow automatically notifies observers without manual emissions.
4. Asynchronously invoke `outboxDispatcher.kick()`.

### 4. Opaque Cursor Pagination via RemoteMediator (DD5)
Positional pagination (offset + limit) causes duplicate or skipped rows during dynamic feed insertions. Use Android Paging 3's `FooItemRemoteMediator` with Room `ItemRemoteKeyEntity` to store server-minted opaque cursor tokens.

---

## Anti-Patterns & Pitfalls

| Anti-Pattern | Why It Fails | Canonical Remediation |
| :--- | :--- | :--- |
| **Positional / Offset Pagination** | Passing `offset=20&limit=20` drifts when feeds re-score or insert items at top. | Pass server-minted opaque cursor tokens (`prevCursor`, `nextCursor`). |
| **Bypassing Database on Reads** | Emitting network responses directly to UI causes visual flickers and breaks offline-first. | Write network items to Room L2; UI only observes Room Flow. |
| **Exposing Network Models to Domain** | Leaks wire serialization changes through business logic and UI layers. | Strictly isolate `NetworkItem` inside `:core:network` and map via `FooItemMapper`. |
| **Un-synchronized Local Mutations** | Mutating in-memory state without persisting to Room or Outbox causes data loss on app kill. | Enclose local updates and outbox insertions inside atomic `db.withTransaction`. |

---

## Implementation Patterns & Templates
- [OfflineFirstFooItemsRepositoryTemplate.md](../assets/OfflineFirstFooItemsRepositoryTemplate.md)
- [OfflineFirstFooDetailRepositoryTemplate.md](../assets/OfflineFirstFooDetailRepositoryTemplate.md)
- [AuthRepositoryTemplate.md](../assets/AuthRepositoryTemplate.md)
- [FooItemMapperTemplate.md](../assets/FooItemMapperTemplate.md)
- [FooDetailMapperTemplate.md](../assets/FooDetailMapperTemplate.md)
- [FooItemRemoteMediatorTemplate.md](../assets/FooItemRemoteMediatorTemplate.md)

---

## References
- [documentation.md](../../core-database-item-dao/references/documentation.md)
- [documentation.md](../../core-database-outbox-dao/references/documentation.md)
- [documentation.md](../../data-model/references/documentation.md)

---

## Documentation Web Links
- https://returnzero.dev/study/mobile/design/android-app-template#dd2
- https://returnzero.dev/study/mobile/design/android-app-template#dd5
- https://returnzero.dev/study/mobile/concepts/architecture#repository-observe-vs-refresh
- https://developer.android.com/topic/libraries/architecture/paging/v3-network-db

---

## Dependencies
- `androidx.room:room-runtime`
- `androidx.room:room-ktx`
- `androidx.paging:paging-runtime`
- `javax.inject:javax.inject`