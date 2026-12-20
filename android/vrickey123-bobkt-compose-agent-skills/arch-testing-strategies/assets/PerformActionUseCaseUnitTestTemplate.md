```kotlin
package com.example.fooapp.feature.foo_list.api.usecase

import com.example.fooapp.core.utils.DataError
import com.example.fooapp.core.utils.Result
import com.example.fooapp.feature.foo_list.api.model.FooActionKind
import com.example.fooapp.feature.foo_list.api.repository.fake.FakeFooItemsRepository
import com.google.common.truth.Truth.assertThat
import kotlinx.coroutines.test.runTest
import org.junit.Assert.assertThrows
import org.junit.Before
import org.junit.Test

/**
 * Layer 1: Pure JVM Unit Test (Return Zero 5-Layer Test Pyramid).
 *
 * Invariants:
 * - Execution Environment: Plain host JVM (src/test).
 * - Execution Time: < 10ms per test method.
 * - Framework Dependencies: Zero Android platform imports (android.*, androidx.*).
 * - Test Doubles: In-memory working Fake ([FakeFooItemsRepository]) conforming to Meszaros taxonomy.
 * - Shift-Left Discipline: Validates business rules, invariants, and validation constraints
 *   at the lowest, cheapest layer before hitting UI or SQLite.
 */
class PerformFooActionUseCaseTest {

    private lateinit var fakeRepository: FakeFooItemsRepository
    private lateinit var useCase: PerformFooActionUseCase

    @Before
    fun setUp() {
        fakeRepository = FakeFooItemsRepository()
        useCase = PerformFooActionUseCase(repository = fakeRepository)
    }

    @Test
    fun comment_withBlankPayload_throwsIllegalArgumentException() = runTest {
        // Assert input validation throws before reaching repository
        val exception = assertThrows(IllegalArgumentException::class.java) {
            useCase(itemId = "item-101", kind = FooActionKind.COMMENT, payload = "   ")
        }
        assertThat(exception).hasMessageThat().contains("Comment body cannot be blank")
        assertThat(fakeRepository.performedActions).isEmpty()
    }

    @Test
    fun comment_withExceedingPayload_throwsIllegalArgumentException() = runTest {
        val longPayload = "a".repeat(501)
        val exception = assertThrows(IllegalArgumentException::class.java) {
            useCase(itemId = "item-101", kind = FooActionKind.COMMENT, payload = longPayload)
        }
        assertThat(exception).hasMessageThat().contains("exceeds maximum 500 characters")
        assertThat(fakeRepository.performedActions).isEmpty()
    }

    @Test
    fun likeAction_delegatesDirectlyToRepository() = runTest {
        // When: Like action triggered with no payload
        val result = useCase(itemId = "item-101", kind = FooActionKind.LIKE)

        // Then: Action recorded in fake repository outbox and returns Result.Success(Unit)
        assertThat(result).isEqualTo(Result.Success(Unit))
        assertThat(fakeRepository.performedActions).containsExactly(
            Triple("item-101", FooActionKind.LIKE, null)
        )
    }

    @Test
    fun likeAction_whenRepositoryFails_returnsTypedNetworkError() = runTest {
        fakeRepository.actionResult = Result.Error(DataError.Network.NO_INTERNET)

        val result = useCase(itemId = "item-101", kind = FooActionKind.LIKE)

        assertThat(result).isEqualTo(Result.Error(DataError.Network.NO_INTERNET))
    }

    @Test
    fun comment_withValidPayload_delegatesToRepository() = runTest {
        val validComment = "Great architectural writeup!"
        val result = useCase(itemId = "item-101", kind = FooActionKind.COMMENT, payload = validComment)

        assertThat(result).isEqualTo(Result.Success(Unit))
        assertThat(fakeRepository.performedActions).containsExactly(
            Triple("item-101", FooActionKind.COMMENT, validComment)
        )
    }
}
```
