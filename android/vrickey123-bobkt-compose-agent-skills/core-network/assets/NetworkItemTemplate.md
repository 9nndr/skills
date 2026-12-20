```kotlin
package com.example.fooapp.core.network.model

import kotlinx.datetime.Instant
import kotlinx.serialization.InternalSerializationApi
import kotlinx.serialization.Serializable

@InternalSerializationApi
@Serializable
data class Counters(
    val likes: Long = 0L,
    val comments: Long = 0L
)

@InternalSerializationApi
@Serializable
data class MyActions(
    val liked: Boolean = false
)

@InternalSerializationApi
@Serializable
sealed interface ItemContent {
    @InternalSerializationApi
    @Serializable
    data class Text(val text: String) : ItemContent
}

@InternalSerializationApi
@Serializable
data class NetworkItem(
    val id: String,
    val authorId: String,
    val createdAt: Instant,
    val content: ItemContent,
    val counters: Counters = Counters(),
    val myActions: MyActions = MyActions(),
)
```
