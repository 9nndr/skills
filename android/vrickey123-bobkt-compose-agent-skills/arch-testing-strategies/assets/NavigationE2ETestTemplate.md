```kotlin
package com.example.fooapp.test.e2e

import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.test.espresso.Espresso
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.example.fooapp.MainActivity
import com.example.fooapp.core.network.client.RemoteDataSource
import com.example.fooapp.core.network.di.NetworkDataSourceModule
import com.example.fooapp.core.network.model.NetworkItem
import com.example.fooapp.core.network.model.NetworkItemContent
import com.example.fooapp.core.network.model.NetworkItemsPage
import dagger.Binds
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.testing.HiltAndroidRule
import dagger.hilt.android.testing.HiltAndroidTest
import dagger.hilt.components.SingletonComponent
import dagger.hilt.testing.TestInstallIn
import kotlinx.datetime.Instant
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import javax.inject.Inject
import javax.inject.Singleton

/**
 * Layer 5: End-to-End Instrumentation Integration Test (Return Zero 5-Layer Test Pyramid).
 *
 * Invariants:
 * - Execution Environment: Android Emulator or Real Device (src/androidTest) via Gradle Managed Devices (GMD).
 * - Execution Time: 2–10 seconds per test.
 * - Test Rules Ordering Rule:
 *     1. [HiltAndroidRule] MUST have order = 0 to inject dependencies prior to Activity creation.
 *     2. [createAndroidComposeRule] MUST have order = 1 to host and launch [MainActivity].
 * - Hermetic Module Replacement: Uses [@TestInstallIn] to replace production network modules with in-memory test doubles.
 * - Process Hermeticity: Orchestrated via ANDROIDX_TEST_ORCHESTRATOR to prevent cross-test static state pollution.
 */
@HiltAndroidTest
@RunWith(AndroidJUnit4::class)
class FooListNavigationE2ETest {

    @get:Rule(order = 0)
    val hiltRule = HiltAndroidRule(this)

    @get:Rule(order = 1)
    val composeTestRule = createAndroidComposeRule<MainActivity>()

    @Inject
    lateinit var fakeRemoteDataSource: FakeE2ERemoteDataSource

    @Before
    fun init() {
        hiltRule.inject()
    }

    @Test
    fun launchApp_displayItems_clickItem_navigatesToDetail_andBack() {
        // Step 1: Verify item is displayed on the main list
        composeTestRule
            .onNodeWithText("E2E Integration Item 101")
            .assertIsDisplayed()

        // Step 2: User clicks the item card to trigger navigation
        composeTestRule
            .onNodeWithText("E2E Integration Item 101")
            .performClick()

        // Step 3: Verify navigation to Detail screen succeeded
        composeTestRule
            .onNodeWithText("Detail View: E2E Integration Item 101")
            .assertIsDisplayed()

        // Step 4: User navigates back via system back / back arrow
        composeTestRule
            .onNodeWithContentDescription("Navigate Back")
            .performClick()

        // Step 5: Verify backstack popped back to list screen
        composeTestRule
            .onNodeWithText("E2E Integration Item 101")
            .assertIsDisplayed()
    }

    // -------------------------------------------------------------------------
    // Hermetic Test Dependency Injection
    // -------------------------------------------------------------------------
    @Module
    @TestInstallIn(
        components = [SingletonComponent::class],
        replaces = [NetworkDataSourceModule::class]
    )
    object FakeNetworkTestModule {

        @Provides
        @Singleton
        fun provideFakeRemoteDataSource(): FakeE2ERemoteDataSource = FakeE2ERemoteDataSource(
            initialItems = listOf(
                NetworkItem(
                    id = "e2e-101",
                    authorId = "author-1",
                    createdAt = Instant.parse("2026-09-15T08:00:00Z"),
                    content = NetworkItemContent.Text("E2E Integration Item 101")
                )
            )
        )

        @Provides
        @Singleton
        fun provideRemoteDataSource(fake: FakeE2ERemoteDataSource): RemoteDataSource = fake
    }

    class FakeE2ERemoteDataSource(
        val initialItems: List<NetworkItem>
    ) : RemoteDataSource {
        override suspend fun getItems(page: Int, pageSize: Int): NetworkItemsPage {
            return NetworkItemsPage(items = initialItems, nextPage = null)
        }
    }
}
```
