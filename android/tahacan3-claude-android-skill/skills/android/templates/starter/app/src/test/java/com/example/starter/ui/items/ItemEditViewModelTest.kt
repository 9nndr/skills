package com.example.starter.ui.items

import android.app.Application
import androidx.compose.ui.text.input.TextFieldValue
import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import com.example.starter.data.AppDatabase
import com.example.starter.data.ItemRepository
import com.example.starter.domain.TitleError
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.test.UnconfinedTestDispatcher
import kotlinx.coroutines.test.resetMain
import kotlinx.coroutines.test.runTest
import kotlinx.coroutines.test.setMain
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

@OptIn(ExperimentalCoroutinesApi::class)
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [35], application = Application::class)
class ItemEditViewModelTest {
    private lateinit var db: AppDatabase
    private lateinit var repo: ItemRepository

    @Before
    fun setUp() {
        // viewModelScope runs on Dispatchers.Main; replace it for the test.
        Dispatchers.setMain(UnconfinedTestDispatcher())
        db = Room.inMemoryDatabaseBuilder(ApplicationProvider.getApplicationContext(), AppDatabase::class.java)
            .allowMainThreadQueries()
            .build()
        repo = ItemRepository(db.itemDao())
    }

    @After
    fun tearDown() {
        db.close()
        Dispatchers.resetMain()
    }

    @Test
    fun `blank title shows an error only after save, and saves nothing`() = runTest {
        val vm = ItemEditViewModel(id = null, repository = repo)
        assertFalse(vm.state.value.showErrors)

        vm.save()

        assertTrue(vm.state.value.showErrors)
        assertEquals(TitleError.Blank, vm.state.value.titleError)
        assertFalse(vm.state.value.done)
        assertEquals(0, repo.items.first().size)
    }

    @Test
    fun `valid item is saved and the screen closes`() = runTest {
        val vm = ItemEditViewModel(id = null, repository = repo)
        vm.onTitleChange(TextFieldValue("Buy milk"))

        vm.save()

        assertTrue(waitUntil { vm.state.value.done })
        assertEquals(listOf("Buy milk"), repo.items.first().map { it.title })
    }

    @Test
    fun `editing loads the item with the cursor at the end`() = runTest {
        val id = repo.save(null, "Call mum", "")
        val vm = ItemEditViewModel(id = id, repository = repo)

        assertTrue(waitUntil { !vm.state.value.loading })
        assertEquals("Call mum", vm.state.value.title.text)
        assertEquals(8, vm.state.value.title.selection.start)
    }

    /** Room runs queries on its own executor, so results arrive on another thread. */
    private fun waitUntil(condition: () -> Boolean): Boolean {
        val end = System.currentTimeMillis() + 5_000
        while (System.currentTimeMillis() < end) {
            if (condition()) return true
            Thread.sleep(10)
        }
        return condition()
    }
}
