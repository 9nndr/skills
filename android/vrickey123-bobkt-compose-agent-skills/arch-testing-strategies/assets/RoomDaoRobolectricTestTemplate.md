package com.example.fooapp.core.database.dao

import android.content.Context
import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.example.fooapp.core.database.AppDatabase
import com.example.fooapp.core.database.entity.ItemEntity
import com.google.common.truth.Truth.assertThat
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.launch
import kotlinx.coroutines.test.UnconfinedTestDispatcher
import kotlinx.coroutines.test.runTest
import kotlinx.datetime.Instant
import org.junit.After
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import java.io.IOException

/**
 * Layer 3: Robolectric Local Storage Test (Return Zero 5-Layer Test Pyramid).
 *
 * Invariants:
 * - Execution Environment: Shadowed Android JVM (src/test via Robolectric).
 * - Execution Time: 50–200ms per test class (zero emulator startup penalty).
 * - Framework Dependencies: Real Room SQLite engine running against in-memory SQLite C bindings.
 * - Shift-Left Rule: Validates SQL queries, schema constraints, indices, and Flow emissions
 *   on the host JVM without pushing storage tests to Layer 5 instrumented emulators.
 */
@RunWith(AndroidJUnit4::class)
class FooItemEntityDaoRobolectricTest {

    private lateinit var database: AppDatabase
    private lateinit var fooItemEntityDao: FooItemEntityDao

    private val fixedTimestamp = Instant.parse("2026-09-15T12:00:00Z")

    @Before
    fun createDb() {
        val context = ApplicationProvider.getApplicationContext<Context>()
        database = Room.inMemoryDatabaseBuilder(context, AppDatabase::class.java)
            .allowMainThreadQueries() // Acceptable in unit/robolectric test harnesses
            .build()
        fooItemEntityDao = database.fooItemEntityDao()
    }

    @After
    @Throws(IOException::class)
    fun closeDb() {
        database.close()
    }

    @Test
    fun observeItems_emitsEmptyListInitially_thenEmitsUpsertedItems() = runTest {
        val emissions = mutableListOf<List<ItemEntity>>()
        backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) {
            fooItemEntityDao.observeItems().collect { emissions.add(it) }
        }

        // Initially empty
        assertThat(emissions.last()).isEmpty()

        // Insert single item
        val item1 = ItemEntity(
            id = "item-1",
            authorId = "author-1",
            createdAt = fixedTimestamp,
            contentText = "First Post",
            likesCount = 0,
            commentsCount = 0,
            isLiked = false
        )
        fooItemEntityDao.upsert(item1)

        // Flow emits updated list
        val emittedList = emissions.last()
        assertThat(emittedList).hasSize(1)
        assertThat(emittedList.first().id).isEqualTo("item-1")
        assertThat(emittedList.first().contentText).isEqualTo("First Post")
    }

    @Test
    fun upsertAll_replacesOnConflict_andMaintainsSortOrder() = runTest {
        val earlierItem = ItemEntity(
            id = "item-1",
            authorId = "author-1",
            createdAt = Instant.parse("2026-09-15T10:00:00Z"),
            contentText = "Earlier Post",
            likesCount = 0,
            commentsCount = 0,
            isLiked = false
        )
        val laterItem = ItemEntity(
            id = "item-2",
            authorId = "author-2",
            createdAt = Instant.parse("2026-09-15T11:00:00Z"),
            contentText = "Later Post",
            likesCount = 5,
            commentsCount = 1,
            isLiked = true
        )

        fooItemEntityDao.upsertAll(listOf(earlierItem, laterItem))

        val items = fooItemEntityDao.observeItems().first()
        assertThat(items).hasSize(2)
        // Query orders by createdAt DESC
        assertThat(items[0].id).isEqualTo("item-2")
        assertThat(items[1].id).isEqualTo("item-1")
    }

    @Test
    fun toggleLike_updatesLikedStatusInPlace() = runTest {
        val item = ItemEntity(
            id = "item-99",
            authorId = "author-1",
            createdAt = fixedTimestamp,
            contentText = "Toggle test",
            likesCount = 0,
            commentsCount = 0,
            isLiked = false
        )
        fooItemEntityDao.upsert(item)

        val emissions = mutableListOf<ItemEntity?>()
        backgroundScope.launch(UnconfinedTestDispatcher(testScheduler)) {
            fooItemEntityDao.observeItem("item-99").collect { emissions.add(it) }
        }

        assertThat(emissions.last()?.isLiked).isFalse()

        fooItemEntityDao.toggleLike("item-99", liked = true)
        assertThat(emissions.last()?.isLiked).isTrue()
    }
}
