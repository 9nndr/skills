```kotlin
package com.example.fooapp.feature.foo_list.ui

import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.pulltorefresh.PullToRefreshBox
import androidx.compose.material3.pulltorefresh.rememberPullToRefreshState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.tooling.preview.Preview
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.example.fooapp.core.ui.component.EmptyState
import com.example.fooapp.core.ui.component.OfflineBanner
import com.example.fooapp.feature.foo_list.FooListItemCard
import com.example.fooapp.feature.foo_list.api.model.FooItem

/**
 * Stateful Route Composable for Stale-While-Revalidate + Pull-to-Refresh list screens.
 * Collects discriminated [FooListUiState] and hoists callbacks to [FooListViewModel].
 */
@Composable
fun FooListStaleWhileRevalidateRoute(
    onFooItemClick: (String) -> Unit,
    modifier: Modifier = Modifier,
    viewModel: FooListViewModel = hiltViewModel()
) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()
    val isOffline by viewModel.isOffline.collectAsStateWithLifecycle()

    FooListStaleWhileRevalidateScreen(
        uiState = uiState,
        isOffline = isOffline,
        onFooItemClick = onFooItemClick,
        onLikeClick = viewModel::onLikeClicked,
        onRefresh = viewModel::onRefresh,
        onSnackbarMessageShown = viewModel::onSnackbarMessageShown,
        modifier = modifier
    )
}

/**
 * Stateless Stale-While-Revalidate Screen Composable.
 * - Renders a persistent [OfflineBanner] driven by [isOffline] (including on [FooListUiState.Empty]).
 * - Renders cached items during [FooListUiState.Cached] and [FooListUiState.Offline].
 * - Never displays a pull-to-refresh spinner when offline.
 * - Consumes short-duration [UserMessage] snackbars (from failed actions/refreshes) via [SnackbarHost] without declaring a nested Scaffold.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun FooListStaleWhileRevalidateScreen(
    uiState: FooListUiState,
    isOffline: Boolean,
    onFooItemClick: (String) -> Unit,
    onLikeClick: (String) -> Unit,
    onRefresh: () -> Unit,
    onSnackbarMessageShown: (Long) -> Unit,
    modifier: Modifier = Modifier
) {
    val pullRefreshState = rememberPullToRefreshState()
    val snackbarHostState = remember { SnackbarHostState() }

    val snackbarMessage = when (uiState) {
        is FooListUiState.Offline -> uiState.snackbarMessage
        is FooListUiState.Cached -> uiState.snackbarMessage
        is FooListUiState.Live -> uiState.snackbarMessage
        else -> null
    }
    val messageText = snackbarMessage?.let { stringResource(it.messageResId) }

    LaunchedEffect(snackbarMessage?.id) {
        if (snackbarMessage != null && messageText != null) {
            snackbarHostState.showSnackbar(messageText)
            onSnackbarMessageShown(snackbarMessage.id)
        }
    }

    Box(modifier = modifier.fillMaxSize()) {
        Column(modifier = Modifier.fillMaxSize()) {
            if (isOffline) {
                OfflineBanner()
            }

            PullToRefreshBox(
                isRefreshing = (uiState as? FooListUiState.Cached)?.refreshing == true,
                onRefresh = onRefresh,
                state = pullRefreshState,
                modifier = Modifier.fillMaxSize()
            ) {
                when (uiState) {
                    is FooListUiState.Live -> FooListItemsContent(
                        items = uiState.items,
                        onFooItemClick = onFooItemClick,
                        onLikeClick = onLikeClick
                    )
                    is FooListUiState.Cached -> FooListItemsContent(
                        items = uiState.items,
                        onFooItemClick = onFooItemClick,
                        onLikeClick = onLikeClick
                    )
                    is FooListUiState.Offline -> FooListItemsContent(
                        items = uiState.items,
                        onFooItemClick = onFooItemClick,
                        onLikeClick = onLikeClick
                    )
                    is FooListUiState.Empty -> {
                        // Keep verticalScroll active so pull-to-refresh gesture remains usable on empty state
                        Box(
                            contentAlignment = Alignment.Center,
                            modifier = Modifier
                                .fillMaxSize()
                                .verticalScroll(rememberScrollState())
                        ) {
                            EmptyState()
                        }
                    }
                }
            }
        }

        SnackbarHost(
            hostState = snackbarHostState,
            modifier = Modifier.align(Alignment.BottomCenter)
        )
    }
}

@Composable
private fun FooListItemsContent(
    items: List<FooItem>,
    onFooItemClick: (String) -> Unit,
    onLikeClick: (String) -> Unit,
    modifier: Modifier = Modifier
) {
    val listState = rememberLazyListState()
    LazyColumn(
        state = listState,
        modifier = modifier.fillMaxSize()
    ) {
        items(
            items = items,
            key = { it.id }
        ) { item ->
            FooListItemCard(
                item = item,
                onClick = { onFooItemClick(item.id) },
                onLikeClick = { onLikeClick(item.id) }
            )
        }
    }
}

@Preview(showBackground = true)
@Composable
private fun FooListStaleWhileRevalidateEmptyPreview() {
    FooListStaleWhileRevalidateScreen(
        uiState = FooListUiState.Empty,
        isOffline = false,
        onFooItemClick = {},
        onLikeClick = {},
        onRefresh = {},
        onSnackbarMessageShown = {}
    )
}
```
