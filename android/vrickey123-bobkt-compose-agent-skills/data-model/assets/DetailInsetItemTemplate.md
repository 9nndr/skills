```kotlin
package com.example.fooapp.feature.foo_detail.api.model

/**
 * Heterogeneous polymorphic content blocks composing a rich detail view.
 * Adheres to vrickey123 Pattern 2 (Detail-Full-Content Inset Hierarchy).
 */
sealed interface DetailInsetItem {
    data class ParagraphInset(
        val text: String
    ) : DetailInsetItem

    data class ImageInset(
        val url: String,
        val aspectRatio: Float,
        val caption: String? = null
    ) : DetailInsetItem

    data class VideoInset(
        val videoUrl: String,
        val durationMs: Long,
        val thumbnailAspectRatio: Float
    ) : DetailInsetItem

    data class HeaderInset(
        val level: Int,
        val title: String
    ) : DetailInsetItem

    data class QuoteInset(
        val quote: String,
        val attribution: String? = null
    ) : DetailInsetItem
}
```
