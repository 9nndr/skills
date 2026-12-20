```kotlin
// =========================================================================
// 1. Domain Interface (:feature:foo-detail-api)
// =========================================================================
package com.example.fooapp.feature.foo_detail.api.repository

import com.example.fooapp.core.utils.DataError
import com.example.fooapp.core.utils.Result
import com.example.fooapp.feature.foo_detail.api.model.FooDetail
import com.example.fooapp.feature.foo_list.api.model.FooActionKind
import kotlinx.coroutines.flow.Flow

/**
 * Authoritative single source of truth repository for full detail content.
 * Adheres to vrickey123 Pattern 2 (Dedicated Detail Model).
 */
interface FooDetailRepository {
    fun observeDetail(itemId: String): Flow<Result<FooDetail, DataError.Local>>
    suspend fun refreshDetail(itemId: String): Result<Unit, DataError.Network>
    suspend fun performAction(itemId: String, kind: FooActionKind, payload: String? = null): Result<Unit, DataError.Network>
}
```

```kotlin
// =========================================================================
// 2. Data Implementation (:feature:foo-detail-data)
// =========================================================================
package com.example.fooapp.feature.foo_detail.data.repository

import androidx.room.RoomDatabase
import androidx.room.withTransaction
import com.example.fooapp.core.database.dao.FooDetailEntityDao
import com.example.fooapp.core.database.dao.OutboxActionDao
import com.example.fooapp.core.database.entity.OutboxActionEntity
import com.example.fooapp.core.network.client.RetrofitRemoteDataSource
import com.example.fooapp.core.network.util.safeRemoteCall
import com.example.fooapp.core.outbox.OutboxDispatcher
import com.example.fooapp.core.utils.DataError
import com.example.fooapp.core.utils.Result
import com.example.fooapp.feature.foo_detail.api.model.FooDetail
import com.example.fooapp.feature.foo_detail.api.repository.FooDetailRepository
import com.example.fooapp.feature.foo_detail.data.mapper.toDomain
import com.example.fooapp.feature.foo_detail.data.mapper.toEntity
import com.example.fooapp.feature.foo_list.api.model.FooActionKind
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.filterNotNull
import kotlinx.coroutines.flow.flowOn
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.onEach
import kotlinx.coroutines.withContext
import java.util.UUID
import javax.inject.Inject

class OfflineFirstFooDetailRepository @Inject constructor(
    private val db: RoomDatabase,
    private val fooDetailEntityDao: FooDetailEntityDao,
    private val outboxActionDao: OutboxActionDao,
    private val remote: RetrofitRemoteDataSource,
    private val outboxDispatcher: OutboxDispatcher,
    private val dispatcher: CoroutineDispatcher,
    scope: CoroutineScope
) : FooDetailRepository {

    // L1 in-memory cache mirror keyed by itemId (<100ms cold read)
    private val l1Cache = MutableStateFlow<Map<String, Result<FooDetail, DataError.Local>>>(emptyMap())

    override fun observeDetail(itemId: String): Flow<Result<FooDetail, DataError.Local>> =
        fooDetailEntityDao.observeDetail(itemId)
            .map { entity -> 
                if (entity != null) Result.Success(entity.toDomain())
                else Result.Error(DataError.Local.NOT_FOUND)
            }
            .catch { emit(Result.Error(DataError.Local.CORRUPTED)) }
            .onEach { result ->
                l1Cache.value = l1Cache.value + (itemId to result)
            }
            .flowOn(dispatcher)

    override suspend fun refreshDetail(itemId: String): Result<Unit, DataError.Network> = withContext(dispatcher) {
        val response = safeRemoteCall { remote.getDetail(itemId) }
        when (response) {
            is Result.Success -> {
                fooDetailEntityDao.upsert(response.data.toEntity())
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
            val actionEntity = OutboxActionEntity(
                id = actionId,
                itemId = itemId,
                kind = kind.name,
                payload = payload,
                state = "PENDING",
                createdAt = System.currentTimeMillis()
            )

            db.withTransaction {
                when (kind) {
                    FooActionKind.LIKE -> fooDetailEntityDao.toggleLike(itemId = itemId, liked = true, delta = 1L)
                    FooActionKind.UNLIKE -> fooDetailEntityDao.toggleLike(itemId = itemId, liked = false, delta = -1L)
                    else -> { /* non-toggle mutations */ }
                }
                outboxActionDao.insert(actionEntity)
            }

            outboxDispatcher.kick()
            Result.Success(Unit)
        } catch (ce: CancellationException) {
            throw ce
        } catch (t: Throwable) {
            Result.Error(DataError.Network.UNKNOWN)
        }
    }
}
```
