```kotlin
package com.example.fooapp.core.database.dao

import androidx.room.Dao
import androidx.room.Query
import androidx.room.Upsert
import com.example.fooapp.core.database.entity.DetailEntity
import kotlinx.coroutines.flow.Flow

/**
 * Room Data Access Object for full detail content cache.
 * Provides cold Flow observations and atomic optimistic updates.
 */
@Dao
interface FooDetailEntityDao {

    @Query("SELECT * FROM details WHERE id = :itemId")
    fun observeDetail(itemId: String): Flow<DetailEntity?>

    @Query("SELECT * FROM details WHERE id = :itemId")
    suspend fun getDetail(itemId: String): DetailEntity?

    @Upsert
    suspend fun upsert(detail: DetailEntity)

    @Query("UPDATE details SET liked = :liked, likeCount = likeCount + :delta WHERE id = :itemId")
    suspend fun toggleLike(itemId: String, liked: Boolean, delta: Long)

    @Query("DELETE FROM details WHERE id = :itemId")
    suspend fun delete(itemId: String)

    @Query("DELETE FROM details")
    suspend fun clearAll()
}
```
