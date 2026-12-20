```kotlin
package com.example.fooapp.core.database.dao

import com.example.fooapp.core.database.entity.DetailEntity
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.test.runTest
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Test

/**
 * Layer 3: Pure Kotlin Fake DAO Test for FooDetailEntityDao.
 * Uses an in-memory test double ([FakeFooDetailEntityDao]) with zero Android framework dependencies.
 *
 * When to Use: Use for fast (<10ms) zero-overhead unit testing on the host JVM
 * without Robolectric or Android emulator startup overhead.
 */
class FooDetailFakeDaoTest {

    private val fooDetailEntityDao: FooDetailEntityDao = FakeFooDetailEntityDao()

    @Test
    fun observeDetail_whenEmpty_emitsNull() = runTest {
        val detail = fooDetailEntityDao.observeDetail("non-existent-id").first()
        assertNull(detail)
    }

    @Test
    fun upsert_and_observeDetail_emitsUpsertedEntity() = runTest {
        val entity = DetailEntity(
            id = "detail-1",
            title = "Test Detail Title",
            body = "Test Detail Body"
        )

        fooDetailEntityDao.upsert(entity)

        val emitted = fooDetailEntityDao.observeDetail("detail-1").first()
        assertNotNull(emitted)
        assertEquals("detail-1", emitted?.id)
        assertEquals("Test Detail Title", emitted?.title)
    }

    @Test
    fun upsert_onConflict_replacesExistingRecord() = runTest {
        val initial = DetailEntity(id = "detail-1", title = "Old Title", body = "Old Body")
        fooDetailEntityDao.upsert(initial)

        val updated = DetailEntity(id = "detail-1", title = "New Title", body = "New Body")
        fooDetailEntityDao.upsert(updated)

        val emitted = fooDetailEntityDao.observeDetail("detail-1").first()
        assertEquals("New Title", emitted?.title)
    }

    private class FakeFooDetailEntityDao : FooDetailEntityDao {
        private val cache = mutableMapOf<String, MutableStateFlow<DetailEntity?>>()

        override fun observeDetail(itemId: String): Flow<DetailEntity?> {
            return cache.getOrPut(itemId) { MutableStateFlow(null) }
        }

        override suspend fun getDetail(itemId: String): DetailEntity? {
            return cache[itemId]?.value
        }

        override suspend fun upsert(detail: DetailEntity) {
            val flow = cache.getOrPut(detail.id) { MutableStateFlow(null) }
            flow.value = detail
        }

        override suspend fun toggleLike(itemId: String, liked: Boolean, delta: Long) {
            val current = cache[itemId]?.value
            if (current != null) {
                cache[itemId]?.value = current.copy(liked = liked)
            }
        }

        override suspend fun delete(itemId: String) {
            cache.remove(itemId)
        }

        override suspend fun clearAll() {
            cache.clear()
        }
    }
}
```
