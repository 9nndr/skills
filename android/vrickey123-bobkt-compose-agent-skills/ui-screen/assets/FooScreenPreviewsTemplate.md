```kotlin
package com.example.fooapp.feature.foo_list

import androidx.compose.runtime.Composable
import androidx.compose.ui.tooling.preview.Preview
import com.example.fooapp.core.ui.R
import com.example.fooapp.feature.foo_list.api.model.FooActions
import com.example.fooapp.feature.foo_list.api.model.FooCounters
import com.example.fooapp.feature.foo_list.api.model.FooItem
import com.example.fooapp.feature.foo_list.api.model.FooItemContent
import kotlinx.datetime.Clock

@Preview(name = "Foo List Screen - Loading", showBackground = true)
@Composable
fun FooListScreenLoadingPreview() {
    FooListScreen(
        uiState = FooListUiState.Loading(isRefreshing = false),
        isOffline = false,
        onFooItemClick = {},
        onLikeClick = {},
        onRefresh = {}
    )
}

@Preview(name = "Foo List Screen - Offline Banner", showBackground = true)
@Composable
fun FooListScreenOfflinePreview() {
    FooListScreen(
        uiState = FooListUiState.Success(items = sampleItems),
        isOffline = true,
        onFooItemClick = {},
        onLikeClick = {},
        onRefresh = {}
    )
}

@Preview(name = "Foo List Screen - Error", showBackground = true)
@Composable
fun FooListScreenErrorPreview() {
    FooListScreen(
        uiState = FooListUiState.Error(messageRes = R.string.error_no_internet),
        isOffline = false,
        onFooItemClick = {},
        onLikeClick = {},
        onRefresh = {}
    )
}

private val sampleItems = listOf(
    FooItem(
        id = "1",
        authorId = "alex",
        createdAt = Clock.System.now(),
        content = FooItemContent.Text("Previewing Return Zero UDF Compose Screen"),
        counters = FooCounters(likes = 10, comments = 2),
        actions = FooActions(liked = true)
    ),
    FooItem(
        id = "2",
        authorId = "sam",
        createdAt = Clock.System.now(),
        content = FooItemContent.Text("Offline-first optimistic updates deliver instant UX."),
        counters = FooCounters(likes = 25, comments = 5),
        actions = FooActions(liked = false)
    )
)
```
