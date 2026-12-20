```kotlin
package com.example.fooapp.feature.foo_list.data.mapper

import com.example.fooapp.core.network.model.NetworkItem
import com.example.fooapp.core.network.model.NetworkItemsPage
import com.example.fooapp.core.database.entity.ItemEntity
import com.example.fooapp.feature.foo_list.api.model.FooActions
import com.example.fooapp.feature.foo_list.api.model.FooCounters
import com.example.fooapp.feature.foo_list.api.model.FooItem
import com.example.fooapp.feature.foo_list.api.model.FooItemContent
import kotlinx.datetime.Instant

/**
 * Three-Model Layout Mappers (Return Zero Architecture).
 *
 * Non-negotiable boundary discipline:
 * - [NetworkItem] / [NetworkItemsPage]: Network wire contract as the server ships it.
 * - [ItemEntity]: SQLite on-disk cache schema that survives migrations.
 * - [FooItem]: Clean domain model consumed by UI and UseCases.
 */

// -------------------------------------------------------------------------
// Network Model -> Local Room Entity
// -------------------------------------------------------------------------

fun NetworkItem.toEntity(): ItemEntity = ItemEntity(
    id = id,
    authorId = authorId,
    createdAt = createdAt,
    contentText = when (content) {
        is FooItemContent.Text -> content.text
        else -> content.toString()
    },
    likesCount = counters.likes,
    commentsCount = counters.comments,
    isLiked = actions.liked
)

fun List<NetworkItem>.toEntities(): List<ItemEntity> = map { it.toEntity() }

// -------------------------------------------------------------------------
// Local Room Entity -> Domain Model
// -------------------------------------------------------------------------

fun ItemEntity.toDomain(): FooItem = FooItem(
    id = id,
    authorId = authorId,
    createdAt = createdAt,
    content = FooItemContent.Text(contentText),
    counters = FooCounters(
        likes = likesCount,
        comments = commentsCount
    ),
    actions = FooActions(
        liked = isLiked
    )
)

fun List<ItemEntity>.toDomain(): List<FooItem> = map { it.toDomain() }

// -------------------------------------------------------------------------
// Network Model -> Domain Model (direct mapping when bypassing cache)
// -------------------------------------------------------------------------

fun NetworkItem.toDomain(): FooItem = FooItem(
    id = id,
    authorId = authorId,
    createdAt = createdAt,
    content = content,
    counters = counters,
    actions = actions
)
```
