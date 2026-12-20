```kotlin
package com.example.fooapp.core.database.entity

import androidx.room.Entity
import androidx.room.PrimaryKey

/**
 * Room SQLite table (`details`) for caching full detail content payloads.
 * Adheres to Return Zero L2 Cache and vrickey123 Pattern 2.
 * Content insets are persisted as serialized JSON or relational rows.
 */
@Entity(tableName = "details")
data class DetailEntity(
    @PrimaryKey
    val id: String,
    val title: String,
    val authorId: String,
    val createdAt: Long,
    val contentJson: String,
    val likeCount: Long,
    val commentCount: Long,
    val liked: Boolean
)
```
