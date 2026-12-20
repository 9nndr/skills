```kotlin
package com.example.fooapp.feature.foo_list.data.mapper

import com.example.fooapp.core.database.entity.ItemEntity
import com.example.fooapp.core.network.model.NetworkActions
import com.example.fooapp.core.network.model.NetworkCounters
import com.example.fooapp.core.network.model.NetworkItem
import com.example.fooapp.core.network.model.NetworkItemContent
import com.example.fooapp.feature.foo_list.api.model.FooActionKind
import com.example.fooapp.feature.foo_list.api.model.FooItem
import com.example.fooapp.feature.foo_list.api.model.FooItemContent
import com.google.common.truth.Truth.assertThat
import kotlinx.datetime.Instant
import org.junit.Test

/**
 * Layer 1: Pure JVM Unit Test (Return Zero 5-Layer Test Pyramid).
 *
 * Invariants:
 * - Execution Environment: Plain host JVM (src/test).
 * - Execution Time: < 5ms per test method.
 * - Framework Dependencies: Zero Android platform imports (android.*, androidx.*).
 * - Three-Model Boundary Defense: Asserts lossless translation and data integrity
 *   across Network wire models, SQLite Room entities, and Clean Domain models.
 */
class FooItemMapperTest {

    private val fixedTimestamp = Instant.parse("2026-09-15T12:00:00Z")

    @Test
    fun networkItem_toEntity_mapsAllFieldsCorrectly() {
        val networkItem = NetworkItem(
            id = "item-42",
            authorId = "author-7",
            createdAt = fixedTimestamp,
            content = NetworkItemContent.Text("Three-tier architecture verified"),
            counters = NetworkCounters(likes = 15, comments = 3),
            actions = NetworkActions(liked = true)
        )

        val entity = networkItem.toEntity()

        assertThat(entity.id).isEqualTo("item-42")
        assertThat(entity.authorId).isEqualTo("author-7")
        assertThat(entity.createdAt).isEqualTo(fixedTimestamp)
        assertThat(entity.contentText).isEqualTo("Three-tier architecture verified")
        assertThat(entity.likesCount).isEqualTo(15)
        assertThat(entity.commentsCount).isEqualTo(3)
        assertThat(entity.isLiked).isTrue()
    }

    @Test
    fun itemEntity_toDomain_mapsAllFieldsCorrectly() {
        val entity = ItemEntity(
            id = "item-42",
            authorId = "author-7",
            createdAt = fixedTimestamp,
            contentText = "Three-tier architecture verified",
            likesCount = 15,
            commentsCount = 3,
            isLiked = true
        )

        val domain = entity.toDomain()

        assertThat(domain.id).isEqualTo("item-42")
        assertThat(domain.authorId).isEqualTo("author-7")
        assertThat(domain.createdAt).isEqualTo(fixedTimestamp)
        assertThat(domain.content).isEqualTo(FooItemContent.Text("Three-tier architecture verified"))
        assertThat(domain.counters.likes).isEqualTo(15)
        assertThat(domain.counters.comments).isEqualTo(3)
        assertThat(domain.actions.liked).isTrue()
    }

    @Test
    fun listMappers_preserveOrderAndElementTransformations() {
        val entities = listOf(
            ItemEntity(id = "1", authorId = "a1", createdAt = fixedTimestamp, contentText = "First", likesCount = 1, commentsCount = 0, isLiked = false),
            ItemEntity(id = "2", authorId = "a2", createdAt = fixedTimestamp, contentText = "Second", likesCount = 5, commentsCount = 2, isLiked = true)
        )

        val domainList = entities.toDomain()

        assertThat(domainList).hasSize(2)
        assertThat(domainList.map { it.id }).containsExactly("1", "2").inOrder()
        assertThat(domainList[0].counters.likes).isEqualTo(1)
        assertThat(domainList[1].counters.likes).isEqualTo(5)
        assertThat(domainList[1].actions.liked).isTrue()
    }
}
```
