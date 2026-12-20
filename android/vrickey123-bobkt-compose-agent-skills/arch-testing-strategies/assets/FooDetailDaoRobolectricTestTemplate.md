```kotlin
package com.example.fooapp.core.database.dao

import android.content.Context
import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.example.fooapp.core.database.AppDatabase
import com.example.fooapp.core.database.entity.DetailEntity
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.test.runTest
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.annotation.Config
import java.io.IOException

/**
 * Layer 3: Real Room In-Memory Database Test for FooDetailEntityDao.
 * Uses [Room.inMemoryDatabaseBuilder] to verify generated SQL `@Query` statements,
 * table constraints, indices, and live Room SQLite Flow emissions.
 *
 * When to Use: Use when verifying complex SQL queries, multi-table joins,
 * or Room compiler-generated table migrations.
 */
@RunWith(AndroidJUnit4::class)
@Config(manifest = Config.NONE)
class FooDetailDaoRobolectricTest {

    private lateinit var database: AppDatabase
    private lateinit var fooDetailEntityDao: FooDetailEntityDao

    @Before
    fun createDb() {
        val context = ApplicationProvider.getApplicationContext<Context>()
        database = Room.inMemoryDatabaseBuilder(context, AppDatabase::class.java)
            .allowMainThreadQueries()
            .build()
        fooDetailEntityDao = database.fooDetailEntityDao()
    }

    @After
    @Throws(IOException::class)
    fun closeDb() {
        database.close()
    }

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
}
```
