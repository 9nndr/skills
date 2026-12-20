```kotlin
package com.example.fooapp.feature.foo_list.ui

import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.example.fooapp.core.ui.theme.AppTheme
import com.example.fooapp.feature.foo_list.FooListScreen
import com.example.fooapp.feature.foo_list.FooListUiState
import com.example.fooapp.feature.foo_list.api.model.FooActions
import com.example.fooapp.feature.foo_list.api.model.FooCounters
import com.example.fooapp.feature.foo_list.api.model.FooItem
import com.example.fooapp.feature.foo_list.api.model.FooItemContent
import com.example.fooapp.feature.foo_list.ui.FooListItemCard
import com.google.common.truth.Truth.assertThat
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

/**
 * Layer 4: Instrumented Compose UI & Semantics Test (src/androidTest).
 * Follows official Android Compose UI Testing documentation:
 * https://developer.android.com/develop/ui/compose/testing
 *
 * Invariants:
 * - Execution Directory: src/androidTest/kotlin/
 * - Execution Environment: Real device, emulator, or Gradle Managed Device (GMD).
 * - Test Runner: @RunWith(AndroidJUnit4::class) with [createComposeRule] or [createAndroidComposeRule].
 * - Focus: Verifies Composable rendering, semantics tree accessibility nodes, and user interaction dispatching.
 */
@RunWith(AndroidJUnit4::class)
class FooListItemCardComposeTest {

    @get:Rule
    val composeTestRule = createComposeRule()

    private val sampleItem = FooItem(
        id = "item-101",
        authorId = "author-42",
        content = FooItemContent.Text("Architecture-driven testing in Jetpack Compose"),
        counters = FooCounters(likes = 12, comments = 3),
        actions = FooActions(liked = false)
    )

    @Test
    fun itemContent_isDisplayedInSemanticsTree() {
        composeTestRule.setContent {
            AppTheme {
                FooListItemCard(
                    item = sampleItem,
                    onClick = {},
                    onLikeClick = {}
                )
            }
        }

        // Assert text node is present and displayed
        composeTestRule
            .onNodeWithText("Architecture-driven testing in Jetpack Compose")
            .assertIsDisplayed()

        // Assert engagement counter strings
        composeTestRule
            .onNodeWithText("12")
            .assertIsDisplayed()
        composeTestRule
            .onNodeWithText("3")
            .assertIsDisplayed()
    }

    @Test
    fun clickingCard_invokesOnClickCallback() {
        var clickedItemId: String? = null

        composeTestRule.setContent {
            AppTheme {
                FooListItemCard(
                    item = sampleItem,
                    onClick = { clickedItemId = sampleItem.id },
                    onLikeClick = {}
                )
            }
        }

        composeTestRule
            .onNodeWithText("Architecture-driven testing in Jetpack Compose")
            .performClick()

        assertThat(clickedItemId).isEqualTo("item-101")
    }

    @Test
    fun clickingLikeButton_invokesOnLikeClickCallback() {
        var likedItemId: String? = null

        composeTestRule.setContent {
            AppTheme {
                FooListItemCard(
                    item = sampleItem,
                    onClick = {},
                    onLikeClick = { likedItemId = sampleItem.id }
                )
            }
        }

        composeTestRule
            .onNodeWithContentDescription("Like")
            .performClick()

        assertThat(likedItemId).isEqualTo("item-101")
    }

    @Test
    fun offlineBanner_isDisplayedWhenIsOfflineIsTrue() {
        composeTestRule.setContent {
            AppTheme {
                FooListScreen(
                    uiState = FooListUiState.Success(items = listOf(sampleItem)),
                    isOffline = true,
                    onFooItemClick = {},
                    onLikeClick = {},
                    onRefresh = {}
                )
            }
        }

        // Return Zero DD4 non-blocking offline banner verification
        composeTestRule
            .onNodeWithText("Offline Mode — changes will sync when connected")
            .assertIsDisplayed()
    }
}
```
