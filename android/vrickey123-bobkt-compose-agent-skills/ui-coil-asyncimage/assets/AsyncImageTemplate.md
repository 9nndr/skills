```kotlin
package com.example.fooapp.core.ui.image

import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.ContentScale
import coil.compose.AsyncImage

@Composable
fun FooItemImage(
    imageUrl: String?,
    aspectRatio: Float,
    contentDescription: String? = null,
    modifier: Modifier = Modifier,
) {
    AsyncImage(
        model = imageUrl,
        contentDescription = contentDescription,
        modifier = modifier
            .fillMaxWidth()
            .aspectRatio(aspectRatio),    // Sets container aspect ratio to prevent layout shift
        contentScale = ContentScale.Crop,
    )
}
```