```kotlin
package com.example.fooapp.core.database.entity

import androidx.room.Entity
import androidx.room.PrimaryKey

/**
 * Stores pagination cursor tokens associated with each item in the Room L2 cache.
 * Paging 3 RemoteMediator uses these opaque cursor strings to query the server
 * for PREPEND and APPEND page windows without relying on drifting offsets.
 */
@Entity(tableName = "item_remote_keys")
data class ItemRemoteKeyEntity(
    @PrimaryKey
    val itemId: String,
    val prevCursor: String?,
    val nextCursor: String?
)
```
