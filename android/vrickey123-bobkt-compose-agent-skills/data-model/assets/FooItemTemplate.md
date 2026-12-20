```kotlin
package com.example.fooapp.feature.foo_list.api.model

import kotlinx.datetime.Instant

sealed interface FooItemContent {
    data class Text(val text: String) : FooItemContent
}

data class FooItem(
    val id: String,
    val authorId: String,
    val createdAt: Instant,
    val content: FooItemContent,
    val counters: FooCounters,
    val actions: FooActions,
    val imageUrl: String? = null,
    val imageAspectRatio: Float? = null,
)
```