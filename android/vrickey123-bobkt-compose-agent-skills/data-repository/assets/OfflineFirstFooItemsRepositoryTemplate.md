```kotlin
// =========================================================================
// 1. Domain Interface (:feature:foo-list-api)
// =========================================================================
package com.example.fooapp.feature.foo_list.api.repository

import com.example.fooapp.core.utils.DataError
import com.example.fooapp.core.utils.Result
import com.example.fooapp.feature.foo_list.api.model.Comment
import com.example.fooapp.feature.foo_list.api.model.FooActionKind
import com.example.fooapp.feature.foo_list.api.model.FooItem
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.emptyFlow

interface FooItemsRepository {
    fun observeItems(): Flow<Result<List<FooItem>, DataError.Local>>
    fun observeItem(itemId: String): Flow<Result<FooItem, DataError.Local>> = emptyFlow()
    fun observeComments(itemId: String): Flow<Result<List<Comment>, DataError.Local>> = emptyFlow()
    
    suspend fun refresh(): Result<Unit, DataError.Network>
    
    suspend fun performAction(itemId: String, kind: FooActionKind, payload: String? = null): Result<Unit, DataError.Network>
}
```

```kotlin
// =========================================================================
// 2. Data Implementation (:feature:foo-list-data)
// =========================================================================
package com.example.fooapp.feature.foo_list.data.repository

import androidx.room.RoomDatabase
import androidx.room.withTransaction
import com.example.fooapp.core.database.dao.FooItemEntityDao
import com.example.fooapp.core.database.dao.OutboxActionDao
import com.example.fooapp.core.database.entity.OutboxActionEntity
import com.example.fooapp.core.network.client.RetrofitRemoteDataSource
import com.example.fooapp.core.network.util.safeRemoteCall
import com.example.fooapp.core.outbox.OutboxDispatcher
import com.example.fooapp.core.utils.DataError
import com.example.fooapp.core.utils.Result
import com.example.fooapp.feature.foo_list.api.model.Comment
import com.example.fooapp.feature.foo_list.api.model.FooActionKind
import com.example.fooapp.feature.foo_list.api.model.FooItem
import com.example.fooapp.feature.foo_list.api.repository.FooItemsRepository
import com.example.fooapp.feature.foo_list.data.mapper.toDomain
import com.example.fooapp.feature.foo_list.data.mapper.toEntities
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.filterNotNull
import kotlinx.coroutines.flow.launchIn
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.onEach
import kotlinx.coroutines.withContext
import java.util.UUID
import javax.inject.Inject

class OfflineFirstFooItemsRepository @Inject constructor(
    private val db: RoomDatabase,
    private val fooItemEntityDao: FooItemEntityDao,
    private val outboxActionDao: OutboxActionDao,
    private val remote: RetrofitRemoteDataSource,
    private val outboxDispatcher: OutboxDispatcher,
    private val dispatcher: CoroutineDispatcher,
    scope: CoroutineScope
) : FooItemsRepository {

    // L1 in-memory StateFlow: hot mirror of L2 Room cache for <100ms cold start
    private val l1 = MutableStateFlow<Result<List<FooItem>, DataError.Local>?>(null)

    init {
        // Room's reactive Flow continuously hydrates the L1 in-memory mirror
        fooItemEntityDao.observeItems()
            .map { entities -> Result.Success(entities.toDomain()) }
            .catch { emit(Result.Error(DataError.Local.CORRUPTED)) }
            .onEach { result -> l1.value = result }
            .launchIn(scope)
    }

    override fun observeItems(): Flow<Result<List<FooItem>, DataError.Local>> = l1.filterNotNull()

    override suspend fun refresh(): Result<Unit, DataError.Network> = withContext(dispatcher) {
        val response = safeRemoteCall { remote.getItems(cursor = null) }
        when (response) {
            is Result.Success -> {
                // Batch write to L2 Room database; L1 automatically hydrates via observer
                fooItemEntityDao.upsertAll(response.data.items.toEntities())
                Result.Success(Unit)
            }
            is Result.Error -> Result.Error(response.error)
        }
    }

    override suspend fun performAction(
        itemId: String,
        kind: FooActionKind,
        payload: String?
    ): Result<Unit, DataError.Network> = withContext(dispatcher) {
        try {
            val actionId = UUID.randomUUID().toString()

            // Atomic Room transaction: mutate local L2 cache & record durable OutboxAction (DD3)
            db.withTransaction {
                applyOptimisticUpdate(itemId, kind, payload)
                outboxActionDao.insert(
                    OutboxActionEntity(
                        id = actionId,
                        itemId = itemId,
                        kind = kind.name,
                        payload = payload
                    )
                )
            }

            // Best-effort wake WorkManager to drain outbox
            outboxDispatcher.kick()
            Result.Success(Unit)
        } catch (ce: CancellationException) {
            throw ce
        } catch (t: Throwable) {
            // Outbox mutations rarely fail via network layer synchronously, 
            // but we map unexpected runtime DB failures here.
            Result.Error(DataError.Network.UNKNOWN)
        }
    }

    private suspend fun applyOptimisticUpdate(
        itemId: String,
        kind: FooActionKind,
        payload: String?
    ) {
        when (kind) {
            FooActionKind.LIKE -> fooItemEntityDao.toggleLike(itemId, liked = true)
            FooActionKind.UNLIKE -> fooItemEntityDao.toggleLike(itemId, liked = false)
            FooActionKind.COMMENT -> {
                // If comment support is added, local comment insertion goes here
            }
        }
    }
}
```
