```kotlin
package com.example.fooapp.feature.foo_detail.data.mapper

import com.example.fooapp.core.database.entity.DetailEntity
import com.example.fooapp.core.network.model.NetworkDetail
import com.example.fooapp.core.network.model.NetworkDetailInset
import com.example.fooapp.feature.foo_detail.api.model.DetailInsetItem
import com.example.fooapp.feature.foo_detail.api.model.FooDetail
import com.example.fooapp.feature.foo_list.api.model.FooActions
import com.example.fooapp.feature.foo_list.api.model.FooCounters
import kotlinx.datetime.Instant
import kotlinx.serialization.encodeToString
import kotlinx.serialization.json.Json

private val json = Json { ignoreUnknownKeys = true }

fun NetworkDetail.toDomain(): FooDetail = FooDetail(
    id = id,
    title = title,
    authorId = authorId,
    createdAt = Instant.parse(createdAt),
    content = content.map { it.toDomain() },
    counters = FooCounters(likes = likeCount, comments = commentCount),
    actions = FooActions(liked = liked)
)

fun NetworkDetail.toEntity(): DetailEntity = DetailEntity(
    id = id,
    title = title,
    authorId = authorId,
    createdAt = Instant.parse(createdAt).toEpochMilliseconds(),
    contentJson = json.encodeToString(content),
    likeCount = likeCount,
    commentCount = commentCount,
    liked = liked
)

fun DetailEntity.toDomain(): FooDetail {
    val insets: List<NetworkDetailInset> = runCatching {
        json.decodeFromString<List<NetworkDetailInset>>(contentJson)
    }.getOrDefault(emptyList())

    return FooDetail(
        id = id,
        title = title,
        authorId = authorId,
        createdAt = Instant.fromEpochMilliseconds(createdAt),
        content = insets.map { it.toDomain() },
        counters = FooCounters(likes = likeCount, comments = commentCount),
        actions = FooActions(liked = liked)
    )
}

fun NetworkDetailInset.toDomain(): DetailInsetItem = when (this) {
    is NetworkDetailInset.Paragraph -> DetailInsetItem.ParagraphInset(text = text)
    is NetworkDetailInset.Image -> DetailInsetItem.ImageInset(url = url, aspectRatio = aspectRatio, caption = caption)
    is NetworkDetailInset.Video -> DetailInsetItem.VideoInset(videoUrl = videoUrl, durationMs = durationMs, thumbnailAspectRatio = thumbnailAspectRatio)
    is NetworkDetailInset.Header -> DetailInsetItem.HeaderInset(level = level, title = title)
    is NetworkDetailInset.Quote -> DetailInsetItem.QuoteInset(quote = quote, attribution = attribution)
}
```
