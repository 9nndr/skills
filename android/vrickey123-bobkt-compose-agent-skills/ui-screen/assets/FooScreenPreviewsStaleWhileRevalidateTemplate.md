```kotlin
package com.example.fooapp.feature.foo_list.ui

import androidx.compose.runtime.Composable
import androidx.compose.ui.tooling.preview.Preview
import com.example.fooapp.core.ui.R
import com.example.fooapp.feature.foo_list.api.model.FooActions
import com.example.fooapp.feature.foo_list.api.model.FooCounters
import com.example.fooapp.feature.foo_list.api.model.FooItem
import com.example.fooapp.feature.foo_list.api.model.FooItemContent
import kotlinx.datetime.Clock

@Preview(name = "Foo List Screen - Live", showBackground = true)
@Composable
fun FooListScreenLivePreview() {
    FooListStaleWhileRevalidateScreen(
        uiState = FooListUiState.Live(items = sampleItems),
        isOffline = false,
        onFooItemClick = {},
        onLikeClick = {},
        onRefresh = {},
        onSnackbarMessageShown = {}
    )
}

@Preview(name = "Foo List Screen - Cached (Refreshing)", showBackground = true)
@Composable
fun FooListScreenCachedRefreshingPreview() {
    FooListStaleWhileRevalidateScreen(
        uiState = FooListUiState.Cached(items = sampleItems, refreshing = true),
        isOffline = false,
        onFooItemClick = {},
        onLikeClick = {},
        onRefresh = {},
        onSnackbarMessageShown = {}
    )
}

@Preview(name = "Foo List Screen - Live (Transient Error Snackbar)", showBackground = true)
@Composable
fun FooListScreenLiveSnackbarPreview() {
    FooListStaleWhileRevalidateScreen(
        uiState = FooListUiState.Live(
            items = sampleItems,
            snackbarMessage = UserMessage(messageResId = R.string.error_server)
        ),
        isOffline = false,
        onFooItemClick = {},
        onLikeClick = {},
        onRefresh = {},
        onSnackbarMessageShown = {}
    )
}

@Preview(name = "Foo List Screen - Offline", showBackground = true)
@Composable
fun FooListScreenOfflinePreview() {
    FooListStaleWhileRevalidateScreen(
        uiState = FooListUiState.Offline(items = sampleItems),
        isOffline = true,
        onFooItemClick = {},
        onLikeClick = {},
        onRefresh = {},
        onSnackbarMessageShown = {}
    )
}

@Preview(name = "Foo List Screen - Empty", showBackground = true)
@Composable
fun FooListScreenEmptyPreview() {
    FooListStaleWhileRevalidateScreen(
        uiState = FooListUiState.Empty,
        isOffline = false,
        onFooItemClick = {},
        onLikeClick = {},
        onRefresh = {},
        onSnackbarMessageShown = {}
    )
}

private val sampleItems = listOf(
    FooItem(
        id = "1",
        authorId = "alex",
        createdAt = Clock.System.now(),
        content = FooItemContent.Text("Previewing Return Zero Stale-While-Revalidate Screen"),
        counters = FooCounters(likes = 10, comments = 2),
        actions = FooActions(liked = true)
    ),
    FooItem(
        id = "2",
        authorId = "sam",
        createdAt = Clock.System.now(),
        content = FooItemContent.Text("Cached data remains visible while offline."),
        counters = FooCounters(likes = 25, comments = 5),
        actions = FooActions(liked = false)
    )
)
```
