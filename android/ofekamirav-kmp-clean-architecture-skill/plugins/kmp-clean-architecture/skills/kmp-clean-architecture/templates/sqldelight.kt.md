# SqlDelight Template

**Location of `.sq` files:** `shared/src/commonMain/sqldelight/<pkg>/<entity>.sq`

## Plugin Setup

`shared/build.gradle.kts`:
```kotlin
plugins {
    alias(libs.plugins.sqldelight) // version <<VERIFY_LATEST>>
}

sqldelight {
    databases {
        create("<Pkg>Database") {
            packageName.set("<pkg>")
        }
    }
}
```

## `.sq` File (offline-first with sync state)

**`shared/src/commonMain/sqldelight/<pkg>/<entity>.sq`**
```sql
CREATE TABLE <Entity>Entity (
    id TEXT NOT NULL PRIMARY KEY,
    ownerId TEXT NOT NULL,
    name TEXT NOT NULL,
    createdAt INTEGER NOT NULL,
    -- Required by the sync manager's last-write-wins conflict rule
    -- (templates/sync-manager.kt.md, shouldOverwriteLocalWithRemote).
    updatedAt INTEGER NOT NULL DEFAULT 0,
    sync_state TEXT NOT NULL DEFAULT 'SYNCED',
    pending_op_id TEXT,
    pending_error TEXT,
    rollback_name TEXT
);

CREATE INDEX <entity>_ownerId ON <Entity>Entity(ownerId);
CREATE INDEX <entity>_syncState ON <Entity>Entity(sync_state);

observeByOwner:
SELECT * FROM <Entity>Entity
WHERE ownerId = ? AND sync_state != 'PENDING_DELETE'
ORDER BY createdAt DESC;

getById:
SELECT * FROM <Entity>Entity WHERE id = ? LIMIT 1;

getAllOnce:
SELECT * FROM <Entity>Entity;

observePendingSync:
SELECT * FROM <Entity>Entity
WHERE sync_state != 'SYNCED'
ORDER BY createdAt ASC;

insertPendingCreate:
INSERT OR REPLACE INTO <Entity>Entity(id, ownerId, name, createdAt, updatedAt, sync_state, pending_op_id)
VALUES (?, ?, ?, ?, ?, 'PENDING_CREATE', ?);

-- Copy current mutable columns aside BEFORE markPendingUpdate, so a failed
-- remote write can restore them.
snapshotForRollback:
UPDATE <Entity>Entity SET rollback_name = name WHERE id = ?;

markPendingUpdate:
UPDATE <Entity>Entity SET name = ?, updatedAt = ?, sync_state = 'PENDING_UPDATE', pending_op_id = ?
WHERE id = ?;

markPendingDelete:
UPDATE <Entity>Entity SET sync_state = 'PENDING_DELETE' WHERE id = ?;

markSynced:
UPDATE <Entity>Entity SET sync_state = 'SYNCED', pending_op_id = NULL, pending_error = NULL,
    rollback_name = NULL
WHERE id = ?;

rollbackPendingCreate:
DELETE FROM <Entity>Entity WHERE pending_op_id = ? AND sync_state = 'PENDING_CREATE';

-- Restore snapshot taken by snapshotForRollback; row goes back to SYNCED.
revertUpdate:
UPDATE <Entity>Entity
SET name = COALESCE(rollback_name, name),
    sync_state = 'SYNCED', pending_op_id = NULL, rollback_name = NULL
WHERE id = ?;

-- Un-hide a row whose remote delete failed.
revertDelete:
UPDATE <Entity>Entity SET sync_state = 'SYNCED'
WHERE id = ? AND sync_state = 'PENDING_DELETE';

deleteFinalized:
DELETE FROM <Entity>Entity WHERE id = ?;

-- CRITICAL: MUST skip rows whose sync_state is PENDING_*. Without the
-- NOT EXISTS guard, a remote snapshot arriving between an optimistic local
-- write and its upload overwrites the user's un-synced edit = DATA LOSS.
upsertSyncedOnly:
INSERT OR REPLACE INTO <Entity>Entity(id, ownerId, name, createdAt, updatedAt, sync_state)
SELECT ?, ?, ?, ?, ?, 'SYNCED'
WHERE NOT EXISTS (
    SELECT 1 FROM <Entity>Entity
    WHERE id = ? AND sync_state IN ('PENDING_CREATE', 'PENDING_UPDATE', 'PENDING_DELETE')
);
```

## DAO Wrapper

Method names match `templates/repository/offline-first.kt.md` and `templates/sync-manager.kt.md` exactly.

**`shared/src/commonMain/kotlin/<pkg>/data/local/dao/<Entity>Dao.kt`**
```kotlin
// SqlDelight names the generated queries class after the .sq FILE, not the
// table: <entity>.sq → <Entity>Queries (database property: <entity>Queries).
class <Entity>Dao(private val queries: <Entity>Queries) {

    fun observeByOwner(ownerId: String): Flow<List<<Entity>>> =
        queries.observeByOwner(ownerId).asFlow().mapToList(Dispatchers.Default)
            .map { rows -> rows.map { it.toDomain() } }

    fun observePendingSync(): Flow<List<<Entity>>> =
        queries.observePendingSync().asFlow().mapToList(Dispatchers.Default)
            .map { rows -> rows.map { it.toDomain() } }

    suspend fun getById(id: String): <Entity>? =
        queries.getById(id).executeAsOneOrNull()?.toDomain()

    suspend fun getAllOnce(): List<<Entity>> =
        queries.getAllOnce().executeAsList().map { it.toDomain() }

    fun insertPendingCreate(entity: <Entity>, opId: String) =
        queries.insertPendingCreate(entity.id, entity.ownerId, entity.name, entity.createdAt, entity.updatedAt, opId)

    fun snapshotForRollback(id: String) = queries.snapshotForRollback(id)

    fun markPendingUpdate(entity: <Entity>, opId: String) =
        queries.markPendingUpdate(entity.name, entity.updatedAt, opId, entity.id)

    fun markPendingDelete(id: String) = queries.markPendingDelete(id)
    fun markSynced(id: String) = queries.markSynced(id)

    fun rollbackPendingCreate(opId: String) = queries.rollbackPendingCreate(opId)
    fun revertUpdate(id: String) = queries.revertUpdate(id)
    fun revertDelete(id: String) = queries.revertDelete(id)
    fun deleteFinalized(id: String) = queries.deleteFinalized(id)

    // Call inside transaction { } from the repository / sync manager.
    // PENDING_* rows are skipped by the query itself (see upsertSyncedOnly).
    fun upsertSyncedOnly(entities: List<<Entity>>) = entities.forEach { e ->
        queries.upsertSyncedOnly(e.id, e.ownerId, e.name, e.createdAt, e.updatedAt, e.id)
    }

    fun transaction(block: () -> Unit) = queries.transaction { block() }
}
```

## DatabaseDriverFactory (expect/actual)

**Common:**
```kotlin
expect class DatabaseDriverFactory {
    fun createDriver(): SqlDriver
}
```

**Android:**
```kotlin
actual class DatabaseDriverFactory(private val context: Context) {
    actual fun createDriver(): SqlDriver =
        AndroidSqliteDriver(<Pkg>Database.Schema, context, "<dbname>.db")
}
```

**iOS (simple):**
```kotlin
actual class DatabaseDriverFactory {
    actual fun createDriver(): SqlDriver =
        NativeSqliteDriver(<Pkg>Database.Schema, "<dbname>.db")
}
```

**iOS (with explicit migration support):** use this variant once you ship `.sqm` migrations — it wires `schema.migrate` into the native driver's upgrade callback:
```kotlin
import app.cash.sqldelight.driver.native.NativeSqliteDriver
import app.cash.sqldelight.driver.native.wrapConnection
import co.touchlab.sqliter.DatabaseConfiguration

actual class DatabaseDriverFactory {
    actual fun createDriver(): SqlDriver {
        val schema = <Pkg>Database.Schema
        val configuration = DatabaseConfiguration(
            name = "<dbname>.db",
            version = schema.version.toInt(),
            create = { connection ->
                wrapConnection(connection) { schema.create(it) }
            },
            upgrade = { connection, oldVersion, newVersion ->
                wrapConnection(connection) {
                    schema.migrate(it, oldVersion.toLong(), newVersion.toLong())
                }
            },
        )
        return NativeSqliteDriver(configuration)
    }
}
```
`co.touchlab.sqliter` ships transitively with the SqlDelight native driver — no extra dependency to declare.

## Migrations

Add `<oldVersion>.sqm` alongside `.sq`:
```sql
-- 1.sqm  (migrate from version 1 to 2)
ALTER TABLE <Entity>Entity ADD COLUMN extraField TEXT;
```

## Room-KMP Alternative

If choosing Room instead of SqlDelight:
- Verify Room KMP stable status against AndroidX Room release notes before adopting.
- Use `@Entity`, `@Dao`, `@Database` annotations. KSP plugin required.
- `DatabaseDriverFactory` not needed — Room handles via `Room.databaseBuilder` (Android) / native paths (iOS — check current Room KMP docs).
- Pattern of DAO + Repository unchanged; only underlying engine differs.