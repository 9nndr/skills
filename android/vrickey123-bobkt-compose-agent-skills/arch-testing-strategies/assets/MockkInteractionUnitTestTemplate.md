```kotlin
package com.example.fooapp.feature.foo_list.api.usecase

import com.example.fooapp.core.analytics.AnalyticsTracker
import com.example.fooapp.feature.foo_list.api.model.FooActionKind
import com.google.common.truth.Truth.assertThat
import io.mockk.Runs
import io.mockk.clearMocks
import io.mockk.coEvery
import io.mockk.coVerify
import io.mockk.confirmVerified
import io.mockk.just
import io.mockk.mockk
import io.mockk.slot
import io.mockk.verify
import kotlinx.coroutines.test.runTest
import org.junit.After
import org.junit.Before
import org.junit.Test

/**
 * Layer 1: MockK Interaction Unit Test (Return Zero Testing Architecture).
 *
 * MockK (https://github.com/mockk/mockk) is the PREFERRED Kotlin mocking library:
 * - Native Kotlin first-class support for coroutines (coEvery, coVerify) without runBlocking hacks.
 * - Mocks Kotlin final classes and methods by default without open-for-testing workarounds.
 * - Idiomatic argument capture via slot<T>() and capture(slot).
 * - Relaxed mocks (mockk(relaxed = true)) for zero-boilerplate dummy stubs.
 *
 * Meszaros Taxonomy Rule:
 * - Use MockK strictly for INTERACTION tests: side-effect verification (analytics, telemetry, push).
 * - For stateful collaborators emitting Flow/StateFlow, prefer in-memory working Fakes.
 */
class TrackFooItemEngagementUseCaseTest {

    private lateinit var analyticsTracker: AnalyticsTracker
    private lateinit var useCase: TrackFooItemEngagementUseCase

    @Before
    fun setUp() {
        // MockK: Create mock with strict verification by default (or relaxed = true if desired)
        analyticsTracker = mockk()
        useCase = TrackFooItemEngagementUseCase(analyticsTracker = analyticsTracker)
    }

    @After
    fun tearDown() {
        // Prevent static / cross-test state leakage
        clearMocks(analyticsTracker)
    }

    @Test
    fun trackLike_invokesAnalyticsWithCapturedParameters() = runTest {
        // Given: Parameter capture slot and coroutine stubbing via coEvery
        val paramsSlot = slot<Map<String, Any>>()
        coEvery { 
            analyticsTracker.logEvent(
                eventName = "item_engagement", 
                params = capture(paramsSlot)
            ) 
        } just Runs

        // When: UseCase invoked
        useCase(itemId = "item-42", kind = FooActionKind.LIKE)

        // Then: Coroutine interaction verified via coVerify
        coVerify(exactly = 1) {
            analyticsTracker.logEvent(
                eventName = "item_engagement",
                params = any()
            )
        }

        // Assert captured payload attributes
        val captured = paramsSlot.captured
        assertThat(captured["item_id"]).isEqualTo("item-42")
        assertThat(captured["action_type"]).isEqualTo("LIKE")
        assertThat(captured["timestamp_epoch"]).isNotNull()

        // Verify no unexpected calls were made to user property APIs
        verify(exactly = 0) { analyticsTracker.setUserProperty(any(), any()) }
        confirmVerified(analyticsTracker)
    }

    @Test
    fun trackComment_recordsCharacterLengthInEventPayload() = runTest {
        val paramsSlot = slot<Map<String, Any>>()
        coEvery { 
            analyticsTracker.logEvent(
                eventName = "item_engagement", 
                params = capture(paramsSlot)
            ) 
        } just Runs

        useCase(
            itemId = "item-42", 
            kind = FooActionKind.COMMENT, 
            commentText = "Excellent Clean Architecture setup"
        )

        coVerify(exactly = 1) {
            analyticsTracker.logEvent(
                eventName = "item_engagement",
                params = any()
            )
        }

        val captured = paramsSlot.captured
        assertThat(captured["action_type"]).isEqualTo("COMMENT")
        assertThat(captured["comment_length"]).isEqualTo(34)
        confirmVerified(analyticsTracker)
    }
}

// -----------------------------------------------------------------------------
// Sample Collaborator & UseCase Under Test
// -----------------------------------------------------------------------------

class TrackFooItemEngagementUseCase(
    private val analyticsTracker: AnalyticsTracker
) {
    suspend operator fun invoke(
        itemId: String,
        kind: FooActionKind,
        commentText: String? = null
    ) {
        val params = mutableMapOf<String, Any>(
            "item_id" to itemId,
            "action_type" to kind.name,
            "timestamp_epoch" to System.currentTimeMillis()
        )
        if (commentText != null) {
            params["comment_length"] = commentText.length
        }
        analyticsTracker.logEvent("item_engagement", params)
    }
}
```
