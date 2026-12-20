```kotlin
package com.example.fooapp.feature.foo_list

import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.pulltorefresh.PullToRefreshBox
import androidx.compose.material3.pulltorefresh.rememberPullToRefreshState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import coil.compose.AsyncImage
import com.example.fooapp.core.ui.component.EmptyState
import com.example.fooapp.core.ui.component.EngagementRow
import com.example.fooapp.core.ui.component.ErrorState
import com.example.fooapp.core.ui.component.OfflineBanner
import com.example.fooapp.feature.foo_list.api.model.FooItem

/**
 * Stateful Route Composable (Google Now in Android pattern).
 * Injects FooListViewModel, collects UI state with lifecycle awareness, and hoists callbacks.
 */
@Composable
fun FooListRoute(
    onFooItemClick: (String) -> Unit,
    modifier: Modifier = Modifier,
    viewModel: FooListViewModel = hiltViewModel()
) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()
    val isOffline by viewModel.isOffline.collectAsStateWithLifecycle()

    FooListScreen(
        uiState = uiState,
        isOffline = isOffline,
        onFooItemClick = onFooItemClick,
        onLikeClick = viewModel::onLikeClicked,
        onRefresh = viewModel::onRefresh,
        modifier = modifier
    )
}

/**
 * Stateless Screen Composable.
 * Pure visual function of immutable UI state and event callback lambdas.
 * Note: Does NOT declare a Scaffold because root AppNav Composable owns the Scaffold.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun FooListScreen(
    uiState: FooListUiState,
    isOffline: Boolean,
    onFooItemClick: (String) -> Unit,
    onLikeClick: (String) -> Unit,
    onRefresh: () -> Unit,
    modifier: Modifier = Modifier
) {
    val pullRefreshState = rememberPullToRefreshState()

    Column(
        modifier = modifier.fillMaxSize()
    ) {
        // Non-blocking persistent connectivity banner (Return Zero DD4)
        if (isOffline) {
            OfflineBanner()
        }

        PullToRefreshBox(
            isRefreshing = uiState is FooListUiState.Loading && uiState.isRefreshing,
            onRefresh = onRefresh,
            state = pullRefreshState,
            modifier = Modifier.fillMaxSize()
        ) {
            when (uiState) {
                is FooListUiState.Loading -> {
                    if (!uiState.isRefreshing) {
                        Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                            CircularProgressIndicator()
                        }
                    }
                }
                is FooListUiState.Success -> {
                    if (uiState.items.isEmpty()) {
                        EmptyState()
                    } else {
                        val listState = rememberLazyListState()
                        LazyColumn(
                            state = listState,
                            modifier = Modifier.fillMaxSize()
                        ) {
                            items(
                                items = uiState.items,
                                key = { it.id } // Stable key ensures recomposition isolation
                            ) { item ->
                                FooListItemCard(
                                    item = item,
                                    onClick = { onFooItemClick(item.id) },
                                    onLikeClick = { onLikeClick(item.id) }
                                )
                            }
                        }
                    }
                }
                is FooListUiState.Error -> {
                    ErrorState(
                        messageRes = uiState.messageRes,
                        onRetry = onRefresh
                    )
                }
            }
        }
    }
}

/**
 * Material3 Card representing a single item in the list.
 * Conforms to UI Hierarchy Tier 4 (Card / List Row).
 */
@Composable
fun FooListItemCard(
    item: FooItem,
    onClick: () -> Unit,
    onLikeClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    Card(
        onClick = onClick,
        colors = CardDefaults.cardColors(
            containerColor = MaterialTheme.colorScheme.surfaceVariant
        ),
        shape = MaterialTheme.shapes.medium,
        modifier = modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 8.dp)
    ) {
        Column {
            // Layout-shift-free image with reserved aspect ratio (Return Zero DD7)
            if (item.imageUrl != null && item.imageAspectRatio != null) {
                AsyncImage(
                    model = item.imageUrl,
                    contentDescription = null,
                    contentScale = ContentScale.Crop,
                    modifier = Modifier
                        .fillMaxWidth()
                        .aspectRatio(item.imageAspectRatio)
                )
            }

            Column(modifier = Modifier.padding(16.dp)) {
                Text(
                    text = item.authorId,
                    style = MaterialTheme.typography.labelMedium,
                    color = MaterialTheme.colorScheme.secondary
                )
                Spacer(modifier = Modifier.height(4.dp))
                Text(
                    text = item.content.text,
                    style = MaterialTheme.typography.bodyMedium
                )
                Spacer(modifier = Modifier.height(8.dp))
                EngagementRow(
                    isLiked = item.actions.liked,
                    likeCount = item.counters.likes,
                    onLikeClick = onLikeClick
                )
            }
        }
    }
}
```
