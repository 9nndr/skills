```kotlin
package com.example.fooapp.feature.foo_list.ui

import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.example.fooapp.core.ui.R
import com.example.fooapp.core.ui.theme.AppTheme
import com.example.fooapp.feature.foo_list.api.model.FooActions
import com.example.fooapp.feature.foo_list.api.model.FooCounters
import com.example.fooapp.feature.foo_list.api.model.FooItem
import com.example.fooapp.feature.foo_list.api.model.FooItemContent
import com.google.common.truth.Truth.assertThat
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

/**
 * Layer 4: Instrumented Compose UI Test for Stale-While-Revalidate [FooListStaleWhileRevalidateScreen].
 *
 * Verifies:
 * - [FooListUiState.Live] renders feed items and consumes short-duration [UserMessage] snackbars via onSnackbarMessageShown
 * - [FooListUiState.Offline] keeps cached items visible and displays persistent OfflineBanner driven by isOffline
 * - [FooListUiState.Empty] displays empty state container (and OfflineBanner when offline)
 */
@RunWith(AndroidJUnit4::class)
class FooListStaleWhileRevalidateScreenComposeTest {

    @get:Rule
    val composeTestRule = createComposeRule()

    private val sampleItem = FooItem(
        id = "item-101",
        authorId = "author-42",
        content = FooItemContent.Text("Stale-While-Revalidate Feed Item"),
        counters = FooCounters(likes = 12, comments = 3),
        actions = FooActions(liked = false)
    )

    @Test
    fun liveState_displaysItems() {
        composeTestRule.setContent {
            AppTheme {
                FooListStaleWhileRevalidateScreen(
                    uiState = FooListUiState.Live(items = listOf(sampleItem)),
                    isOffline = false,
                    onFooItemClick = {},
                    onLikeClick = {},
                    onRefresh = {},
                    onSnackbarMessageShown = {}
                )
            }
        }

        composeTestRule
            .onNodeWithText("Stale-While-Revalidate Feed Item")
            .assertIsDisplayed()
    }

    @Test
    fun liveStateWithSnackbar_consumesTransientErrorMessage() {
        val shownMessageIds = mutableListOf<Long>()
        val message = UserMessage(id = 42L, messageResId = R.string.error_server)

        composeTestRule.setContent {
            AppTheme {
                FooListStaleWhileRevalidateScreen(
                    uiState = FooListUiState.Live(
                        items = listOf(sampleItem),
                        snackbarMessage = message
                    ),
                    isOffline = false,
                    onFooItemClick = {},
                    onLikeClick = {},
                    onRefresh = {},
                    onSnackbarMessageShown = { shownMessageIds.add(it) }
                )
            }
        }

        composeTestRule
            .onNodeWithText("Stale-While-Revalidate Feed Item")
            .assertIsDisplayed()

        composeTestRule.mainClock.advanceTimeBy(5_000)
        composeTestRule.waitForIdle()
        assertThat(shownMessageIds).containsExactly(42L)
    }

    @Test
    fun offlineState_displaysCachedItems_andOfflineBanner() {
        composeTestRule.setContent {
            AppTheme {
                FooListStaleWhileRevalidateScreen(
                    uiState = FooListUiState.Offline(items = listOf(sampleItem)),
                    isOffline = true,
                    onFooItemClick = {},
                    onLikeClick = {},
                    onRefresh = {},
                    onSnackbarMessageShown = {}
                )
            }
        }

        composeTestRule
            .onNodeWithText("Stale-While-Revalidate Feed Item")
            .assertIsDisplayed()
        composeTestRule
            .onNodeWithText("No internet connection. Browsing cached content.")
            .assertIsDisplayed()
    }

    @Test
    fun emptyState_displaysEmptyPlaceholder() {
        composeTestRule.setContent {
            AppTheme {
                FooListStaleWhileRevalidateScreen(
                    uiState = FooListUiState.Empty,
                    isOffline = false,
                    onFooItemClick = {},
                    onLikeClick = {},
                    onRefresh = {},
                    onSnackbarMessageShown = {}
                )
            }
        }

        composeTestRule
            .onNodeWithText("No items available")
            .assertIsDisplayed()
    }

    @Test
    fun emptyOfflineState_displaysOfflineBannerAndEmptyPlaceholder() {
        composeTestRule.setContent {
            AppTheme {
                FooListStaleWhileRevalidateScreen(
                    uiState = FooListUiState.Empty,
                    isOffline = true,
                    onFooItemClick = {},
                    onLikeClick = {},
                    onRefresh = {},
                    onSnackbarMessageShown = {}
                )
            }
        }

        composeTestRule
            .onNodeWithText("No internet connection. Browsing cached content.")
            .assertIsDisplayed()
        composeTestRule
            .onNodeWithText("No items available")
            .assertIsDisplayed()
    }
}
```
