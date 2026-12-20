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
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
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
import com.example.fooapp.feature.foo_detail.api.model.DetailInsetItem
import com.example.fooapp.feature.foo_detail.api.model.FooDetail

@Composable
fun FooDetailPattern2Route(
    onBackClick: () -> Unit,
    modifier: Modifier = Modifier,
    viewModel: FooDetailPattern2ViewModel = hiltViewModel()
) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()

    FooDetailPattern2Screen(
        uiState = uiState,
        onBackClick = onBackClick,
        onLikeClick = viewModel::onLikeClicked,
        modifier = modifier
    )
}

/**
 * Stateless Detail Screen for Pattern 2 (Dedicated Detail Model with Inset Hierarchy).
 * Renders polymorphic content blocks via LazyColumn (zero CLS, lazy inflation).
 */
@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun FooDetailPattern2Screen(
    uiState: FooDetailPattern2UiState,
    onBackClick: () -> Unit,
    onLikeClick: () -> Unit,
    modifier: Modifier = Modifier,
    onRetry: () -> Unit = {}
) {
    Column(modifier = modifier.fillMaxSize()) {
        TopAppBar(
            title = { Text("Article Detail") },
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
            is FooDetailPattern2UiState.Loading -> {
                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    CircularProgressIndicator()
                }
            }
            is FooDetailPattern2UiState.Success -> {
                val detail = uiState.detail
                LazyColumn(
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(horizontal = 16.dp)
                ) {
                    item {
                        Text(
                            text = detail.title,
                            style = MaterialTheme.typography.headlineMedium,
                            modifier = Modifier.padding(vertical = 12.dp)
                        )

                        EngagementRow(
                            isLiked = detail.actions.liked,
                            likeCount = detail.counters.likes,
                            onLikeClick = onLikeClick,
                            leadingContent = {
                                Text(
                                    text = "By ${detail.authorId}",
                                    style = MaterialTheme.typography.labelMedium,
                                    color = MaterialTheme.colorScheme.secondary
                                )
                            }
                        )

                        Spacer(modifier = Modifier.height(16.dp))
                    }

                    // Heterogeneous Inset Items Rendering
                    items(
                        items = detail.content,
                        key = { inset -> inset.hashCode() }
                    ) { inset ->
                        DetailInsetBlock(inset = inset)
                        Spacer(modifier = Modifier.height(12.dp))
                    }
                }
            }
            is FooDetailPattern2UiState.Error -> {
                ErrorState(
                    messageRes = uiState.messageRes,
                    onRetry = onRetry
                )
            }
        }
    }
}

@Composable
fun DetailInsetBlock(
    inset: DetailInsetItem,
    modifier: Modifier = Modifier
) {
    when (inset) {
        is DetailInsetItem.ParagraphInset -> {
            Text(
                text = inset.text,
                style = MaterialTheme.typography.bodyLarge,
                modifier = modifier.fillMaxWidth()
            )
        }
        is DetailInsetItem.ImageInset -> {
            Column(modifier = modifier.fillMaxWidth()) {
                AsyncImage(
                    model = inset.url,
                    contentDescription = inset.caption ?: "Detail image",
                    contentScale = ContentScale.Crop,
                    modifier = Modifier
                        .fillMaxWidth()
                        .aspectRatio(inset.aspectRatio)
                )
                if (inset.caption != null) {
                    Text(
                        text = inset.caption,
                        style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        modifier = Modifier.padding(top = 4.dp)
                    )
                }
            }
        }
        is DetailInsetItem.VideoInset -> {
            Card(
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant),
                modifier = modifier
                    .fillMaxWidth()
                    .aspectRatio(inset.thumbnailAspectRatio)
            ) {
                Box(modifier = Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    Text(
                        text = "Video Player (${inset.durationMs / 1000}s)",
                        style = MaterialTheme.typography.labelLarge
                    )
                }
            }
        }
        is DetailInsetItem.HeaderInset -> {
            Text(
                text = inset.title,
                style = if (inset.level <= 1) MaterialTheme.typography.headlineSmall else MaterialTheme.typography.titleMedium,
                modifier = modifier
                    .fillMaxWidth()
                    .padding(vertical = 8.dp)
            )
        }
        is DetailInsetItem.QuoteInset -> {
            Card(
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.primaryContainer),
                modifier = modifier.fillMaxWidth()
            ) {
                Column(modifier = Modifier.padding(16.dp)) {
                    Text(
                        text = "\"${inset.quote}\"",
                        style = MaterialTheme.typography.bodyLarge
                    )
                    if (inset.attribution != null) {
                        Text(
                            text = "— ${inset.attribution}",
                            style = MaterialTheme.typography.labelSmall,
                            modifier = Modifier.padding(top = 8.dp)
                        )
                    }
                }
            }
        }
    }
}
```
