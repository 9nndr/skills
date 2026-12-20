```kotlin
package com.example.fooapp.core.database.entity

import androidx.room.Entity
import androidx.room.Index
import androidx.room.PrimaryKey
import kotlinx.datetime.Instant

/**
 * Normalized Room SQLite entity surviving schema migrations and driving reactive L2 cache.
 * Implements the Local Storage layer of the canonical Three-Model Layout.
 */
@Entity(
    tableName = "items",
    indices = [
        Index(value = ["createdAt"]),
        Index(value = ["authorId"])
    ]
)
data class FooItemEntity(
    @PrimaryKey
    val id: String,
    val authorId: String,
    val createdAt: Instant,
    val contentText: String,
    val likesCount: Long = 0,
    val commentsCount: Long = 0,
    val isLiked: Boolean = false,
    val imageUrl: String? = null,
    val imageAspectRatio: Float? = null
)
```
