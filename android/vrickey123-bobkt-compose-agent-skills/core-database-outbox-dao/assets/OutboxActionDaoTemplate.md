```kotlin
package com.example.fooapp.core.database.dao

import androidx.room.Dao
import androidx.room.Query
import androidx.room.Upsert
import com.example.fooapp.core.database.entity.OutboxActionEntity

@Dao
interface OutboxActionDao {
    @Query("SELECT * FROM outbox_actions WHERE state = 'PENDING' ORDER BY createdAt ASC")
    suspend fun all(): List<OutboxActionEntity>

    @Upsert
    suspend fun insert(action: OutboxActionEntity)

    @Query("DELETE FROM outbox_actions WHERE id IN (:opIds)")
    suspend fun deleteByOpIds(opIds: List<String>)

    @Query("SELECT COUNT(*) FROM outbox_actions WHERE state = 'PENDING'")
    suspend fun count(): Int
}
```