```kotlin
package com.example.fooapp.feature.foo_detail

import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import coil.compose.AsyncImage
import com.example.fooapp.core.ui.component.EngagementRow
import com.example.fooapp.core.ui.component.ErrorState
import com.example.fooapp.feature.foo_list.api.model.FooItem

@Composable
fun FooDetailRoute(
    onBackClick: () -> Unit,
    modifier: Modifier = Modifier,
    viewModel: FooDetailViewModel = hiltViewModel()
) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()

    FooDetailScreen(
        uiState = uiState,
        onBackClick = onBackClick,
        onLikeClick = viewModel::onLikeClicked,
        modifier = modifier
    )
}

/**
 * Stateless Detail Screen Composable.
 * Note: Does NOT declare a Scaffold because the root AppNav Composable owns the Scaffold.
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun FooDetailScreen(
    uiState: FooDetailUiState,
    onBackClick: () -> Unit,
    onLikeClick: () -> Unit,
    modifier: Modifier = Modifier,
    onRetry: () -> Unit = {}
) {
    Column(modifier = modifier.fillMaxSize()) {
        TopAppBar(
            title = { Text("Foo Detail") },
            navigationIcon = {
                IconButton(onClick = onBackClick) {
                    Icon(
                        imageVector = Icons.AutoMirrored.Filled.ArrowBack,
                        contentDescription = "Navigate back"
                    )
                }
            }
        )

        when (uiState) {
            is FooDetailUiState.Loading -> {
                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator()
                }
            }
            is FooDetailUiState.Success -> {
                val item = uiState.fooItemDetail.item
                Column(
                    modifier = Modifier
                        .fillMaxSize()
                        .verticalScroll(rememberScrollState())
                ) {
                    // Image with reserved aspect ratio to eliminate layout shift (DD7)
                    if (item.imageUrl != null && item.imageAspectRatio != null) {
                        AsyncImage(
                            model = item.imageUrl,
                            contentDescription = "Attached image",
                            contentScale = ContentScale.Crop,
                            modifier = Modifier
                                .fillMaxWidth()
                                .aspectRatio(item.imageAspectRatio)
                        )
                    }

                    Column(modifier = Modifier.padding(16.dp)) {
                        EngagementRow(
                            isLiked = item.actions.liked,
                            likeCount = item.counters.likes,
                            onLikeClick = onLikeClick,
                            leadingContent = {
                                Text(
                                    text = "Author: ${item.authorId}",
                                    style = MaterialTheme.typography.labelMedium,
                                    color = MaterialTheme.colorScheme.secondary
                                )
                            }
                        )

                        Spacer(modifier = Modifier.height(16.dp))

                        Text(
                            text = item.content.text,
                            style = MaterialTheme.typography.bodyLarge
                        )
                    }
                }
            }
            is FooDetailUiState.Error -> {
                ErrorState(
                    messageRes = uiState.messageRes,
                    onRetry = onRetry
                )
            }
        }
    }
}
```
