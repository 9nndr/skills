---
name: core-database-item-dao
description: Room L2 on-disk SQLite item caching, reactive cold Flow queries, batch upserts, and PagingSource integration in :core:database.
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-09-15'
  keywords:
  - Room Database
  - Room DAO
  - SQLite
  - ItemEntity
  - PagingSource
---

# Local Storage: Room Item DAO & Remote Keys

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| `AppDatabase` | Central RoomDatabase instance for `:core:database` holding entity graphs and DAO accessors for the entire app. |
| `ItemEntity` | L2 SQLite database table (`items`) caching feed items across process restarts. |
| `FooItemEntityDao` | Room DAO interface exposing cold reactive `Flow<List<ItemEntity>>` and `@Upsert`. |
| `ItemRemoteKeyEntity` | Table tracking next/previous opaque pagination cursors for Paging 3. |
| `DetailEntity` | Pattern 2 dedicated SQLite table caching full editorial content and serialized insets. |

## Core Rules & Guardrails
1. **Explicit Table & Indices**: Declare `@Entity(tableName = "items")` with indexed sort columns (`@Index("createdAt")`).
2. **Cold Reactive Flows**: Return `Flow<List<ItemEntity>>` from DAOs; Room emits automatically upon table change.
3. **Batch `@UpsertAll`**: Ingest remote pages via batch upserts within a single transaction to prevent disk contention.
4. **Pattern 1 Default**: Default to `ItemEntity` / `FooItemEntityDao`; use `DetailEntity` / `FooDetailEntityDao` only when requested.
5. **AppDatabase Name Customization**: The database file name in `AppDatabaseHiltModule` must not be equal to `"fooApp-appdatabase.db"`. The `"fooApp"` prefix must be replaced with the consuming project's app name.
6. **DAO Testing Strategy Selection**:
   - Use **`FooDetailDaoRobolectricTestTemplate.md`** (Real Room in-memory SQLite DB) when validating complex `@Query` SQL string syntax, multi-table joins, or schema migration rules.
   - Use **`FooDetailFakeDaoTestTemplate.md`** (Pure Kotlin Fake DAO) when performing fast (<10ms) zero-overhead unit testing on the host JVM without Robolectric or emulator startup overhead.

## Code Templates & Assets
- [AppDatabaseTemplate.md](assets/AppDatabaseTemplate.md): RoomDatabase definition for the app-wide SQLite database.
- [AppDatabaseHiltModuleTemplate.md](assets/AppDatabaseHiltModuleTemplate.md): Singleton Hilt module providing AppDatabase and DAOs.
- [FooItemEntityTemplate.md](assets/FooItemEntityTemplate.md): Room entity schema for feed items.
- [FooItemEntityDaoTemplate.md](assets/FooItemEntityDaoTemplate.md): Reactive queries, batch upsert, and PagingSource DAO.
- [DetailEntityTemplate.md](assets/DetailEntityTemplate.md): Pattern 2 dedicated detail cache entity.
- [FooDetailEntityDaoTemplate.md](assets/FooDetailEntityDaoTemplate.md): Pattern 2 dedicated detail DAO.
- [FooDetailDaoRobolectricTestTemplate.md](../arch-testing-strategies/assets/FooDetailDaoRobolectricTestTemplate.md): Real Room in-memory SQLite database test template for complex query verification.
- [FooDetailFakeDaoTestTemplate.md](../arch-testing-strategies/assets/FooDetailFakeDaoTestTemplate.md): Pure Kotlin Fake DAO test template for fast (<10ms) zero-overhead unit testing.
- [ItemRemoteKeyEntity.md](assets/ItemRemoteKeyEntity.md): Paging 3 cursor storage entity.
- [ItemRemoteKeyDao.md](assets/ItemRemoteKeyDao.md): Cursor query and clear DAO operations.

## References
- [Item DAO Documentation](references/documentation.md)
- [Room Persistence Library Guide](https://developer.android.com/training/data-storage/room)

## Trigger Phrases
- "FooItemEntityDao", "FooDetailEntityDao", "ItemEntity", "Room L2 cache"
- "ItemEntityDao", "DetailEntityDao", "ItemRemoteKeyEntity", "SQLite batch upsert"
