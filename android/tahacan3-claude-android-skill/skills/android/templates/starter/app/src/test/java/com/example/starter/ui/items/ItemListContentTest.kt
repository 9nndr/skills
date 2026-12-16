package com.example.starter.ui.items

import android.app.Application
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import com.example.starter.domain.Item
import com.example.starter.ui.theme.StarterTheme
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode

/** Compose UI tests of the stateless content run under Robolectric: no emulator needed. */
@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
@Config(sdk = [35], application = Application::class)
class ItemListContentTest {
    @get:Rule
    val compose = createComposeRule()

    @Test
    fun `empty list offers the first item`() {
        var added = 0
        compose.setContent {
            StarterTheme(darkTheme = false) {
                ItemListContent(ItemListState(loading = false), onAdd = { added++ }, onOpen = {}, onSettings = {})
            }
        }

        compose.onNodeWithText("No items yet").assertIsDisplayed()
        compose.onNodeWithText("Add your first item").performClick()
        assertEquals(1, added)
    }

    @Test
    fun `items show with their count and open on tap`() {
        var opened = -1L
        val items = listOf(Item(7, "Buy milk", "Oat", 0, 0), Item(8, "Call mum", "", 0, 0))
        compose.setContent {
            StarterTheme(darkTheme = false) {
                ItemListContent(ItemListState(loading = false, items = items), onAdd = {}, onOpen = { opened = it }, onSettings = {})
            }
        }

        compose.onNodeWithText("2 items").assertIsDisplayed()
        compose.onNodeWithText("Buy milk").performClick()
        assertEquals(7L, opened)
    }
}
