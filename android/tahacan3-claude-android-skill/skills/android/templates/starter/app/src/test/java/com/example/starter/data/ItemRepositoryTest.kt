package com.example.starter.data

import android.app.Application
import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.test.runTest
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

/** A real Room database in memory, under Robolectric: tests the SQL and the mapping together. */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35], application = Application::class)
class ItemRepositoryTest {
    private lateinit var db: AppDatabase
    private var time = 1_000L
    private lateinit var repo: ItemRepository

    @Before
    fun setUp() {
        db = Room.inMemoryDatabaseBuilder(ApplicationProvider.getApplicationContext(), AppDatabase::class.java)
            .allowMainThreadQueries()
            .build()
        repo = ItemRepository(db.itemDao(), now = { time })
    }

    @After
    fun tearDown() = db.close()

    @Test
    fun `save creates, then updates the same row`() = runTest {
        val id = repo.save(null, "  Milk ", "")
        time = 2_000L
        repo.save(id, "Oat milk", "2 cartons")

        val item = repo.get(id)!!
        assertEquals("Oat milk", item.title)
        assertEquals("2 cartons", item.note)
        assertEquals(1_000L, item.createdAt)
        assertEquals(2_000L, item.updatedAt)
        assertEquals(1, repo.items.first().size)
    }

    @Test
    fun `newest change comes first`() = runTest {
        val first = repo.save(null, "First", "")
        time = 2_000L
        repo.save(null, "Second", "")
        time = 3_000L
        repo.save(first, "First, edited", "")

        assertEquals(listOf("First, edited", "Second"), repo.items.first().map { it.title })
    }

    @Test
    fun `delete removes the row`() = runTest {
        val id = repo.save(null, "Gone soon", "")
        repo.delete(id)
        assertNull(repo.get(id))
    }
}
