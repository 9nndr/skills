```kotlin
package com.example.fooapp.feature.foo_detail.api.model

import com.example.fooapp.feature.foo_list.api.model.FooActions
import com.example.fooapp.feature.foo_list.api.model.FooCounters
import kotlinx.datetime.Instant

/**
 * Domain entity representing the authoritative full content payload for a detail view.
 * Adheres to vrickey123 Pattern 2 (Dedicated Detail Model).
 * Contains heterogeneous rich insets (paragraphs, images, videos, quotes).
 */
data class FooDetail(
    val id: String,
    val title: String,
    val authorId: String,
    val createdAt: Instant,
    val content: List<DetailInsetItem>,
    val counters: FooCounters = FooCounters(),
    val actions: FooActions = FooActions()
)
```
