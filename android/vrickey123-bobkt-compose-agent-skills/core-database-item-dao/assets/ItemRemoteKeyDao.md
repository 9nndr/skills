```kotlin
package com.example.fooapp.core.database.dao

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import com.example.fooapp.core.database.entity.ItemRemoteKeyEntity

@Dao
interface ItemRemoteKeyDao {
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertAll(remoteKeys: List<ItemRemoteKeyEntity>)

    @Query("SELECT * FROM item_remote_keys WHERE itemId = :itemId")
    suspend fun getRemoteKeyForItemId(itemId: String): ItemRemoteKeyEntity?

    @Query("DELETE FROM item_remote_keys")
    suspend fun clearRemoteKeys()
}
```
