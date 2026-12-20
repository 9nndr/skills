# FooItem Entity DAO (Local Storage)
The `FooItemEntityDao` manages the Room on-disk L2 cache for domain items. In the Return Zero offline-first architecture, Room serves as the single local read source-of-truth.

The UI and ViewModel observe cold Kotlin `Flow`s from the database. When the network layer fetches new items or an optimistic mutation occurs, writing to Room triggers Room's invalidation tracker, which automatically re-emits down the Flow to the repository and UI.

## Component Overview

| Attribute | Specification |
| :--- | :--- |
| **Layer & Scope** | Local Storage (`:core:database`) |
| **Primary API** | `AppDatabase`, `FooItemEntityDao`, `FooDetailEntityDao`, `ItemRemoteKeyDao` |
| **Key Collaborators** | `AppDatabase`, `OfflineFirstFooItemsRepository`, `FooItemRemoteMediator` |

---

## Public API

| Function / Query | Parameters | Return Type | Concurrency / Dispatcher | Description |
| :--- | :--- | :--- | :--- | :--- |
| `observeItems()` | None | `Flow<List<ItemEntity>>` | Cold `Flow` | Real-time reactive stream of cached items ordered by `createdAt DESC`. |
| `observeItem()` | `itemId: String` | `Flow<ItemEntity?>` | Cold `Flow` | Real-time reactive stream for a single entity by ID. |
| `observeDetail()` | `itemId: String` | `Flow<DetailEntity?>` | Cold `Flow` | Real-time reactive stream of full detail payload from `details` table (Pattern 2). |
| `getPagingSource()` | None | `PagingSource<Int, ItemEntity>` | Cold `PagingSource` | Powers Paging 3 paginated feed with automatic invalidation tracking. |
| `upsert()` | `item: ItemEntity` | `Unit` | `suspend` (`Dispatchers.IO`) | Inserts or updates a single cached item row. |
| `upsertDetail()` | `detail: DetailEntity` | `Unit` | `suspend` (`Dispatchers.IO`) | Inserts or updates a single cached detail row (Pattern 2). |
| `upsertAll()` | `items: List<ItemEntity>` | `Unit` | `suspend` (`Dispatchers.IO`) | Batch inserts or updates a list of items within a single write transaction. |
| `toggleLike()` | `itemId: String, liked: Boolean` | `Unit` | `suspend` (`Dispatchers.IO`) | Atomic UPDATE query modifying local like state for optimistic UI feedback (<16ms). |

---

## Data Models & Schema

### `AppDatabase` (`Room Database`)
*Central application-wide `RoomDatabase` defined in `:core:database`, unifying the SQLite schema graph and providing single-instance connection pooling for all features.*

| Attribute / Property | Specification | Description |
| :--- | :--- | :--- |
| `entities` | `[ItemEntity::class, OutboxActionEntity::class]` | Root entity registration list (with optional `DetailEntity`, `ItemRemoteKeyEntity`). |
| `version` | `1` | Database schema version for migration tracking. |
| `exportSchema` | `true` | Exports schema JSON for migration validation. |
| `Scope` | `@Singleton` | Instantiated once via `AppDatabaseHiltModule` across the app process. |

### `ItemEntity` (`Room Entity`)
*Represents the normalized local SQLite table (`items`) surviving migrations and driving reactive L2 cache.*

| Column / Field | SQLite / Kotlin Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `TEXT` (`String`) | Primary Key | Authoritative item ID matching server entity. |
| `authorId` | `TEXT` (`String`) | NOT NULL | User identifier of the entity author. |
| `createdAt` | `INTEGER` (`Instant`) | NOT NULL, Indexed | Epoch milliseconds timestamp; primary sort index. |
| `title` | `TEXT` (`String`) | NOT NULL | Item display title / payload text. |
| `likeCount` | `INTEGER` (`Long`) | NOT NULL | Server-authoritative aggregate like counter. |
| `commentCount` | `INTEGER` (`Long`) | NOT NULL | Server-authoritative aggregate comment counter. |
| `liked` | `INTEGER` (`Boolean`) | NOT NULL | Local viewer optimistic like state. |
| `imageUrl` | `TEXT` (`String?`) | NULLABLE | CDN image asset URL. |
| `imageAspectRatio` | `REAL` (`Float?`) | NULLABLE | Pre-computed image aspect ratio for zero-CLS rendering. |

### `ItemRemoteKeyEntity` (`Room Entity`)
*SQLite table (`item_remote_keys`) tracking opaque cursor tokens for Paging 3 pagination (Return Zero DD5).*

| Column / Field | SQLite / Kotlin Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `itemId` | `TEXT` (`String`) | Primary Key | Item identifier corresponding to the cached page item. |
| `prevCursor` | `TEXT` (`String?`) | NULLABLE | Opaque token for prepending previous page. |
| `nextCursor` | `TEXT` (`String?`) | NULLABLE | Opaque token for appending subsequent page. |

### `DetailEntity` (`Room Entity - Pattern 2`)
*SQLite table (`details`) caching full detail content payloads and serialized insets for offline viewing.*

| Column / Field | SQLite / Kotlin Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `TEXT` (`String`) | Primary Key | Authoritative item ID matching server entity. |
| `title` | `TEXT` (`String`) | NOT NULL | Item headline or display title. |
| `authorId` | `TEXT` (`String`) | NOT NULL | Author identifier. |
| `createdAt` | `INTEGER` (`Long`) | NOT NULL | Epoch millis timestamp. |
| `contentJson` | `TEXT` (`String`) | NOT NULL | Serialized JSON array of polymorphic insets. |
| `likeCount` | `INTEGER` (`Long`) | NOT NULL | Aggregate like counter. |
| `commentCount` | `INTEGER` (`Long`) | NOT NULL | Aggregate comment counter. |
| `liked` | `INTEGER` (`Boolean`) | NOT NULL | Local viewer optimistic like state. |

---

## Code Example

```kotlin
@Dao
interface FooItemEntityDao {
    @Query("SELECT * FROM items ORDER BY createdAt DESC")
    fun observeItems(): Flow<List<ItemEntity>>

    @Query("SELECT * FROM items WHERE id = :itemId")
    fun observeItem(itemId: String): Flow<ItemEntity?>

    @Query("SELECT * FROM items ORDER BY createdAt DESC")
    fun getPagingSource(): PagingSource<Int, ItemEntity>

    @Upsert
    suspend fun upsert(item: ItemEntity)

    @Upsert
    suspend fun upsertAll(items: List<ItemEntity>)

    @Query("UPDATE items SET liked = :liked WHERE id = :itemId")
    suspend fun toggleLike(itemId: String, liked: Boolean)
}
```

---

## Architectural Rules & Guardrails

### 1. Room is the Single Local Read Source-of-Truth
The UI never observes raw network responses directly. The network refreshes the L2 database, and Room's invalidation tracker emits new state through cold Flows to the repository and ViewModel.

### 2. Cold Flows for Automatic Re-emission
Read queries return cold `Flow<T>`. Any insert, update, or delete automatically updates all active observers without manual polling or rebinding.

### 3. Batch Operations via `@UpsertAll`
When paginated items arrive from the network, insert or update them in a single batch transaction using `@UpsertAll` to minimize disk I/O and prevent multiple re-emission cascades.

### 4. Optimistic Local Updates
Local user actions (such as toggling like) modify the database row immediately before or alongside queuing the outbox mutation, delivering immediate tap-to-render feedback (<16ms frame budget).

### 5. Paging 3 Integration via `PagingSource`
Room automatically generates an invalidation-aware `PagingSource<Int, ItemEntity>` when annotated with `@Query`. It drives Paging 3's `RemoteMediator` pipeline while maintaining Room as the single source of truth.

---

## Anti-Patterns & Pitfalls

| Anti-Pattern | Why It Fails | Canonical Remediation |
| :--- | :--- | :--- |
| **Returning Domain `Item` from DAO** | Violates Three-Model Layout and tightly couples Room schema to presentation layer. | Return `ItemEntity` from DAO and map to `FooItem` in repository layer. |
| **Blocking Queries on Main Thread** | Disk operations block UI frame rendering, dropping frames and violating <16ms budget. | Mark queries as `suspend` or return reactive `Flow`. |
| **Manual Polling Timers** | Consumes radio power and CPU cycles continuously. | Subscribe to Room's reactive `Flow` driven by invalidation tracking. |
| **Overwriting Unsettled Optimistic State** | Replacing local entity with stale server response reverts optimistic changes before outbox ACKs. | Preserve local pending outbox actions during head-page upsert. |

## Implementation Patterns & Templates
- [AppDatabaseTemplate.md](../assets/AppDatabaseTemplate.md)
- [AppDatabaseHiltModuleTemplate.md](../assets/AppDatabaseHiltModuleTemplate.md)
- [FooItemEntityTemplate.md](../assets/FooItemEntityTemplate.md)
- [FooItemEntityDaoTemplate.md](../assets/FooItemEntityDaoTemplate.md)
- [DetailEntityTemplate.md](../assets/DetailEntityTemplate.md)
- [FooDetailEntityDaoTemplate.md](../assets/FooDetailEntityDaoTemplate.md)
- [ItemRemoteKeyEntity.md](../assets/ItemRemoteKeyEntity.md)
- [ItemRemoteKeyDao.md](../assets/ItemRemoteKeyDao.md)

## References
- [documentation.md](../../data-model/references/documentation.md)
- [documentation.md](../../core-database-outbox-dao/references/documentation.md)
- [documentation.md](../../data-repository/references/documentation.md)

## Documentation Web Links
- https://developer.android.com/training/data-storage/room
- https://developer.android.com/training/data-storage/room/migrating-db-versions
- https://returnzero.dev/study/mobile/design/android-app-template#design
- https://returnzero.dev/study/mobile/design/android-app-template#dd5
- https://returnzero.dev/study/mobile/concepts/persistence#room
- https://developer.android.com/training/data-storage/room

## Dependencies
- `androidx.room:room-runtime`
- `androidx.room:room-ktx`
- `androidx.room:room-paging`
- `androidx.paging:paging-runtime`