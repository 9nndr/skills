```kotlin
package com.example.fooapp.feature.foo_list.api.repository.fake

import com.example.fooapp.core.utils.DataError
import com.example.fooapp.core.utils.Result
import com.example.fooapp.feature.foo_list.api.model.Comment
import com.example.fooapp.feature.foo_list.api.model.FooActionKind
import com.example.fooapp.feature.foo_list.api.model.FooItem
import com.example.fooapp.feature.foo_list.api.repository.FooItemsRepository
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.filterNotNull

/**
 * Layer 1 & 2: Working In-Memory Test Double (Meszaros Taxonomy).
 *
 * Why Fake over MockK/Mockito?
 * - Return Zero Rule: Repositories and Data Sources emit reactive Streams ([Flow] / [StateFlow])
 *   wrapping typed [Result] values.
 * - Mock stubs cannot faithfully replicate hot StateFlow replay caches, emission timing, or backpressure.
 * - Working in-memory fakes backed by [MutableStateFlow] allow test authors to simulate realistic
 *   cache invalidations, typed [DataError] emissions, and mutations without brittle re-stubbing.
 */
class FakeFooItemsRepository : FooItemsRepository {

    private val itemsFlow = MutableStateFlow<Result<List<FooItem>, DataError.Local>>(
        Result.Success(emptyList())
    )
    private val itemFlows = mutableMapOf<String, MutableStateFlow<Result<FooItem, DataError.Local>?>>()
    private val commentsFlows = mutableMapOf<String, MutableStateFlow<Result<List<Comment>, DataError.Local>>>()

    var refreshResult: Result<Unit, DataError.Network> = Result.Success(Unit)
    var actionResult: Result<Unit, DataError.Network> = Result.Success(Unit)
    var onRefreshHook: (suspend () -> Unit)? = null
    var refreshCallCount: Int = 0
        private set

    val performedActions = mutableListOf<Triple<String, FooActionKind, String?>>()

    // -------------------------------------------------------------------------
    // FooItemsRepository Interface Implementation
    // -------------------------------------------------------------------------

    override fun observeItems(): Flow<Result<List<FooItem>, DataError.Local>> =
        itemsFlow.asStateFlow()

    override fun observeItem(itemId: String): Flow<Result<FooItem, DataError.Local>> {
        return itemFlows.getOrPut(itemId) { MutableStateFlow(null) }
            .asStateFlow()
            .filterNotNull()
    }

    override fun observeComments(itemId: String): Flow<Result<List<Comment>, DataError.Local>> {
        return commentsFlows.getOrPut(itemId) {
            MutableStateFlow(Result.Success(emptyList()))
        }.asStateFlow()
    }

    override suspend fun refresh(): Result<Unit, DataError.Network> {
        refreshCallCount++
        onRefreshHook?.invoke()
        return refreshResult
    }

    override suspend fun performAction(
        itemId: String,
        kind: FooActionKind,
        payload: String?
    ): Result<Unit, DataError.Network> {
        performedActions.add(Triple(itemId, kind, payload))
        if (actionResult is Result.Error) return actionResult

        // Optimistically update in-memory items if LIKE action
        if (kind == FooActionKind.LIKE) {
            val currentResult = itemsFlow.value
            if (currentResult is Result.Success) {
                val updatedList = currentResult.data.map { item ->
                    if (item.id == itemId) {
                        val wasLiked = item.actions.liked
                        item.copy(
                            actions = item.actions.copy(liked = !wasLiked),
                            counters = item.counters.copy(
                                likes = if (wasLiked) item.counters.likes - 1 else item.counters.likes + 1
                            )
                        )
                    } else {
                        item
                    }
                }
                itemsFlow.value = Result.Success(updatedList)
            }
        }
        return Result.Success(Unit)
    }

    // -------------------------------------------------------------------------
    // Test Control Helpers
    // -------------------------------------------------------------------------

    fun emitItems(items: List<FooItem>) {
        itemsFlow.value = Result.Success(items)
    }

    fun emitError(error: DataError.Local) {
        itemsFlow.value = Result.Error(error)
    }

    fun emitItem(item: FooItem) {
        itemFlows.getOrPut(item.id) { MutableStateFlow(Result.Success(item)) }.value =
            Result.Success(item)
    }

    fun emitItemError(itemId: String, error: DataError.Local) {
        itemFlows.getOrPut(itemId) { MutableStateFlow(Result.Error(error)) }.value =
            Result.Error(error)
    }

    fun emitComments(itemId: String, comments: List<Comment>) {
        commentsFlows.getOrPut(itemId) { MutableStateFlow(Result.Success(comments)) }.value =
            Result.Success(comments)
    }

    fun clear() {
        itemsFlow.value = Result.Success(emptyList())
        itemFlows.clear()
        commentsFlows.clear()
        performedActions.clear()
        refreshResult = Result.Success(Unit)
        actionResult = Result.Success(Unit)
        onRefreshHook = null
        refreshCallCount = 0
    }
}
```
