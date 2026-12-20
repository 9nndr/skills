```kotlin
package com.example.fooapp.core.database.dao

import androidx.paging.PagingSource
import androidx.room.Dao
import androidx.room.Query
import androidx.room.Upsert
import com.example.fooapp.core.database.entity.ItemEntity
import kotlinx.coroutines.flow.Flow

@Dao
interface FooItemEntityDao {
    @Query("SELECT * FROM items ORDER BY createdAt DESC")
    fun observeItems(): Flow<List<ItemEntity>>

    @Query("SELECT * FROM items WHERE id = :itemId")
    fun observeItem(itemId: String): Flow<ItemEntity?>

    @Query("SELECT * FROM items ORDER BY createdAt DESC")
    fun getPagingSource(): PagingSource<Int, ItemEntity>

    @Upsert
    suspend fun upsert(item: ItemEntity)

    @Upsert
    suspend fun upsertAll(items: List<ItemEntity>)

    @Query("UPDATE items SET myActions = :liked WHERE id = :itemId")
    suspend fun toggleLike(itemId: String, liked: Boolean)
}
```
