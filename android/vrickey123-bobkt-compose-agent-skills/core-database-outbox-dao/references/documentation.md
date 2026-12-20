# Outbox DAO (Local Storage)

An `OutboxAction` is stored in the same Room SQLite database as the cached domain entities such as `FooItemEntity`. The outbox meets mobile's offline-first goal by providing a FIFO queue for user action mutations in case a POST request fails in an atomic transaction. This ensures that pending user modifications survive process death, network drops, and device reboots that would otherwise cause lost user-generated content (see [Return Zero App Template](https://returnzero.dev/study/mobile/design/android-app-template)).

---

## Component Overview

| Attribute | Specification |
| :--- | :--- |
| **Layer & Scope** | Local Storage (`:core:database`) |
| **Primary API** | `OutboxActionDao`, `OutboxActionEntity` |
| **Key Collaborators** | `AppDatabase`, `OfflineFirstFooItemsRepository`, `OutboxDispatcher` |

---

## Public API

| Function / Query | Parameters | Return Type | Concurrency / Dispatcher | Description |
| :--- | :--- | :--- | :--- | :--- |
| `all()` | None | `List<OutboxActionEntity>` | `suspend` (`Dispatchers.IO`) | Retrieves all pending outbox actions ordered by FIFO `createdAt ASC`. |
| `insert()` | `action: OutboxActionEntity` | `Unit` | `suspend` (`Dispatchers.IO`) | Enqueues durable outbox action with client UUID idempotency key. |
| `deleteByOpIds()` | `opIds: List<String>` | `Unit` | `suspend` (`Dispatchers.IO`) | Atomically deletes outbox rows upon 2xx backend confirmation. |
| `count()` | None | `Int` | `suspend` (`Dispatchers.IO`) | Returns count of pending unsynced outbox actions. |

---

## Data Models & Schema

### `OutboxActionEntity` (`Room Entity`)
*SQLite table (`outbox_actions`) storing durable, pending client mutations.*

| Column / Field | SQLite / Kotlin Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `TEXT` (`String`) | Primary Key | Client-generated UUID serving as the network idempotency key. |
| `itemId` | `TEXT` (`String`) | NOT NULL, Indexed | Foreign item ID undergoing mutation. |
| `kind` | `TEXT` (`String`) | NOT NULL | Action discriminator (`LIKE`, `UNLIKE`, `COMMENT`). |
| `payload` | `TEXT` (`String?`) | NULLABLE | Serialized mutation payload body. |
| `state` | `TEXT` (`String`) | NOT NULL | Action lifecycle status (`PENDING`, `SENT`, `FAILED`). |
| `createdAt` | `INTEGER` (`Long`) | NOT NULL | Timestamp epoch millis for strict FIFO drain ordering. |

---

## Code Example

```kotlin
@Dao
interface OutboxActionDao {
    @Query("SELECT * FROM outbox_actions WHERE state = 'PENDING' ORDER BY createdAt ASC")
    suspend fun all(): List<OutboxActionEntity>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insert(action: OutboxActionEntity)

    @Query("DELETE FROM outbox_actions WHERE id IN (:opIds)")
    suspend fun deleteByOpIds(opIds: List<String>)

    @Query("SELECT COUNT(*) FROM outbox_actions WHERE state = 'PENDING'")
    suspend fun count(): Int
}
```

---

## Architectural Rules & Guardrails

### 1. Optimistic Mutations & Durable Outbox (Return Zero Deep Dive 03)
User actions (`LIKE`, `UNLIKE`, `COMMENT`) execute inside an atomic SQLite transaction (`db.withTransaction`):
1. Mutate local L2 cache immediately (`itemDao.toggleLike`).
2. Insert an `OutboxActionEntity` with a client-minted UUID idempotency key.
3. Commit transaction within the `<16ms` frame budget.
4. Asynchronously drain outbox rows via `WorkManager` (`ExistingWorkPolicy.KEEP` for burst coalescing), deleting rows only upon verified 2xx server confirmation.

### 2. Strict FIFO Queue Ordering
Queries selecting pending rows must order by `createdAt ASC` to ensure user actions are delivered to backend wire surfaces in the exact order they occurred on the client.

### 3. Deletion Only on 2xx Confirmation
Outbox rows are deleted **only** after receiving an authoritative 2xx ACK from the REST API. On transient network failures or 5xx server errors, rows remain in `PENDING` state and are retried with exponential backoff.

---

## Anti-Patterns & Pitfalls

| Anti-Pattern | Why It Fails | Canonical Remediation |
| :--- | :--- | :--- |
| **Non-Atomic Outbox Insertion** | Writing to cache without queuing outbox causes lost mutations on unexpected process kills. | Enclose cache write and outbox insert within `appDatabase.withTransaction`. |
| **Deleting Outbox Rows Before 2xx ACK** | Dropped HTTP packets or timeouts permanently lose user actions. | Only invoke `deleteByOpIds` after verifying HTTP 200/201 response. |
| **Missing FIFO Ordering** | Out-of-order execution causes inverted state mutations (e.g. `Unlike` executing before `Like`). | Query pending actions with `ORDER BY createdAt ASC`. |
| **Server-Minted Idempotency Keys** | Network retries generate new IDs, causing duplicate actions on backend. | Mint idempotency key client-side via `UUID.randomUUID().toString()`. |

---

## Implementation Patterns & Templates
- [OutboxActionDaoTemplate.md](../assets/OutboxActionDaoTemplate.md)

---

## References
- [documentation.md](../../data-model/references/documentation.md)
- [documentation.md](../../core-outbox-dispatcher/references/documentation.md)
- [documentation.md](../../core-database-item-dao/references/documentation.md)

---

## Documentation Web Links
- https://returnzero.dev/study/mobile/design/android-app-template#dd3
- https://developer.android.com/training/data-storage/room

---

## Dependencies
- `androidx.room:room-runtime`
- `androidx.room:room-ktx`