```kotlin
package com.example.fooapp.feature.foo_list.ui

import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier

@Composable
fun FooListContent(
    state: FooListUiState,
    onLike: (itemId: String) -> Unit
) {
    Box(modifier = Modifier.fillMaxSize()) {
        FooList(
            items = state.items,
            onLike = onLike
        )
    }
}
```