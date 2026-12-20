```kotlin
package com.example.fooapp.core.network.client

import com.example.fooapp.core.network.model.NetworkItem
import com.example.fooapp.core.network.model.NetworkItemsPage
import com.example.fooapp.core.network.model.NetworkOutboxActionRequest
import com.example.fooapp.core.network.model.NetworkOutboxActionResponse
import kotlinx.coroutines.test.runTest
import kotlinx.serialization.InternalSerializationApi
import org.junit.Assert.assertEquals
import org.junit.Test
import java.io.IOException

/**
 * Layer 3: Pure Kotlin Fake RemoteDataSource Test Double.
 * Implements [RemoteDataSource] in pure Kotlin without spinning up an HTTP server.
 *
 * When to Use: Use for fast (<10ms) zero-overhead unit testing of Repositories and UseCases on the host JVM.
 */
@OptIn(InternalSerializationApi::class)
class FakeRemoteDataSourceTest {

    private val fakeRemoteDataSource = FakeRemoteDataSource()

    @Test
    fun getItems_returnsFakeItemsPage() = runTest {
        fakeRemoteDataSource.itemsToReturn = listOf(
            NetworkItem(id = "item-1", title = "Fake Title", content = "Fake Content")
        )

        val page = fakeRemoteDataSource.getItems()

        assertEquals(1, page.items.size)
        assertEquals("item-1", page.items[0].id)
    }

    private class FakeRemoteDataSource : RemoteDataSource {
        var itemsToReturn: List<NetworkItem> = emptyList()
        var shouldThrowError = false

        override suspend fun getItems(cursor: String?, limit: Int): NetworkItemsPage {
            if (shouldThrowError) throw IOException("Simulated network outage")
            return NetworkItemsPage(items = itemsToReturn)
        }

        override suspend fun getItemDetail(itemId: String): NetworkItem {
            if (shouldThrowError) throw IOException("Simulated network outage")
            return itemsToReturn.first { it.id == itemId }
        }

        override suspend fun getDetail(itemId: String): Nothing {
            throw UnsupportedOperationException()
        }

        override suspend fun performAction(
            itemId: String,
            actionId: String,
            action: NetworkOutboxActionRequest
        ): NetworkOutboxActionResponse {
            throw UnsupportedOperationException()
        }
    }
}
```
