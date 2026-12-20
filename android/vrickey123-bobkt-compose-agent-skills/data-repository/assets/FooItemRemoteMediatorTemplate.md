```kotlin
package com.example.fooapp.feature.foo_list.data.repository

import androidx.paging.ExperimentalPagingApi
import androidx.paging.LoadType
import androidx.paging.PagingState
import androidx.paging.RemoteMediator
import androidx.room.RoomDatabase
import androidx.room.withTransaction
import com.example.fooapp.core.database.dao.FooItemEntityDao
import com.example.fooapp.core.database.dao.ItemRemoteKeyDao
import com.example.fooapp.core.database.entity.ItemEntity
import com.example.fooapp.core.database.entity.ItemRemoteKeyEntity
import com.example.fooapp.core.network.client.RemoteDataSource
import com.example.fooapp.core.network.model.NetworkItemsPage
import com.example.fooapp.feature.foo_list.data.mapper.toEntities
import retrofit2.HttpException
import java.io.IOException
import javax.inject.Inject

/**
 * Paging 3 [RemoteMediator] managing opaque-cursor pagination boundaries
 * between [RemoteDataSource] and Room L2 cache (Return Zero Deep Dive 05).
 *
 * Rules:
 * 1. Room is the single local source of truth; UI observes Room's PagingSource.
 * 2. Cursors are completely opaque server-minted strings; never parsed or computed client-side.
 * 3. Clearing/inserting remote keys and upserting cached items executes within a single [db.withTransaction].
 */
@OptIn(ExperimentalPagingApi::class)
class FooItemRemoteMediator @Inject constructor(
    private val db: RoomDatabase,
    private val fooItemEntityDao: FooItemEntityDao,
    private val remoteKeyDao: ItemRemoteKeyDao,
    private val remoteDataSource: RemoteDataSource
) : RemoteMediator<Int, ItemEntity>() {

    override suspend fun initialize(): InitializeAction {
        // Launch initial network refresh on start to hydrate cache
        return InitializeAction.LAUNCH_INITIAL_REFRESH
    }

    override suspend fun load(
        loadType: LoadType,
        state: PagingState<Int, ItemEntity>
    ): MediatorResult {
        return try {
            val cursor: String? = when (loadType) {
                LoadType.REFRESH -> {
                    // Head refresh starts from the top with null cursor
                    val remoteKey = getRemoteKeyClosestToCurrentPosition(state)
                    remoteKey?.nextCursor ?: null
                }
                LoadType.PREPEND -> {
                    // Chronological feed sorted DESC; prepends are loaded via push or explicit refresh
                    return MediatorResult.Success(endOfPaginationReached = true)
                }
                LoadType.APPEND -> {
                    val remoteKey = getRemoteKeyForLastItem(state)
                    val nextCursor = remoteKey?.nextCursor
                    if (nextCursor == null) {
                        return MediatorResult.Success(endOfPaginationReached = remoteKey != null)
                    }
                    nextCursor
                }
            }

            val page: NetworkItemsPage = remoteDataSource.getItems(
                cursor = cursor,
                limit = state.config.pageSize
            )

            val endOfPaginationReached = page.nextCursor == null

            db.withTransaction {
                if (loadType == LoadType.REFRESH) {
                    remoteKeyDao.clearRemoteKeys()
                }

                val keys = page.items.map { item ->
                    ItemRemoteKeyEntity(
                        itemId = item.id,
                        prevCursor = cursor,
                        nextCursor = page.nextCursor
                    )
                }

                remoteKeyDao.insertAll(keys)
                fooItemEntityDao.upsertAll(page.items.toEntities())
            }

            MediatorResult.Success(endOfPaginationReached = endOfPaginationReached)
        } catch (e: IOException) {
            MediatorResult.Error(e)
        } catch (e: HttpException) {
            MediatorResult.Error(e)
        }
    }

    private suspend fun getRemoteKeyForLastItem(state: PagingState<Int, ItemEntity>): ItemRemoteKeyEntity? {
        return state.pages.lastOrNull { it.data.isNotEmpty() }?.data?.lastOrNull()?.let { item ->
            remoteKeyDao.getRemoteKeyForItemId(item.id)
        }
    }

    private suspend fun getRemoteKeyClosestToCurrentPosition(state: PagingState<Int, ItemEntity>): ItemRemoteKeyEntity? {
        return state.anchorPosition?.let { position ->
            state.closestItemToPosition(position)?.id?.let { itemId ->
                remoteKeyDao.getRemoteKeyForItemId(itemId)
            }
        }
    }
}
```
