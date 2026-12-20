```kotlin
package com.example.fooapp.core.outbox.worker

import com.example.fooapp.core.database.dao.OutboxActionDao
import com.example.fooapp.core.database.entity.OutboxActionEntity
import kotlinx.coroutines.test.runTest
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Layer 3: Pure Kotlin Fake Test for Outbox Action Draining.
 *
 * When to Use: Use for fast (<10ms) zero-overhead unit testing on the host JVM
 * without Robolectric or WorkManager test harness startup overhead.
 */
class SyncWorkerFakeTest {

    private val fakeDao = FakeOutboxActionDao()

    @Test
    fun outboxActionDao_drainsPendingActionsSuccessfully() = runTest {
        val entity = OutboxActionEntity(
            id = "op-1",
            itemId = "item-1",
            kind = "LIKE",
            payload = null
        )
        fakeDao.insert(entity)

        assertEquals(1, fakeDao.count())
        fakeDao.deleteByOpIds(listOf("op-1"))

        assertEquals(0, fakeDao.count())
        assertTrue(fakeDao.all().isEmpty())
    }

    private class FakeOutboxActionDao : OutboxActionDao {
        val entities = mutableListOf<OutboxActionEntity>()

        override suspend fun all(): List<OutboxActionEntity> = entities.toList()

        override suspend fun deleteByOpIds(opIds: List<String>) {
            entities.removeAll { it.id in opIds }
        }

        override suspend fun count(): Int = entities.size

        override suspend fun insert(action: OutboxActionEntity) {
            entities.add(action)
        }
    }
}
```
