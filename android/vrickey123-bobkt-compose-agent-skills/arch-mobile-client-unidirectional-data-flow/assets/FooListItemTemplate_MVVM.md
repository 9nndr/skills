```kotlin
package com.example.fooapp.feature.foo_list.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.FavoriteBorder
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import coil.compose.AsyncImage
import com.example.fooapp.feature.foo_list.api.model.FooItem

@Composable
fun FooListItem(
    item: FooItem,
    onLike: (String) -> Unit
) {
    Column {
        if (item.content.text.isNotEmpty()) Text(item.content.text)

        if (item.imageUrl != null && item.imageAspectRatio != null) {
            Box(
                Modifier
                    .aspectRatio(item.imageAspectRatio)
            ) {
                AsyncImage(model = item.imageUrl, contentDescription = null)
            }
        }

        // Pass the item and lambda down to the engagement row
        EngagementRow(item = item, onLike = onLike)
    }
}

@Composable
private fun EngagementRow(
    item: FooItem,
    onLike: (String) -> Unit
) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.End, // Right-aligns the heart icon
        verticalAlignment = Alignment.CenterVertically
    ) {
        IconButton(onClick = { onLike(item.id) }) {
            Icon(
                imageVector = Icons.Default.FavoriteBorder,
                contentDescription = "Like Item"
            )
        }
    }
}
```