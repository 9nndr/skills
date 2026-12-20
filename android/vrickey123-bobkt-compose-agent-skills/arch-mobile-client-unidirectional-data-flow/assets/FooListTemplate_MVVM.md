```kotlin
package com.example.fooapp.feature.foo_list.ui

import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.runtime.Composable
import com.example.fooapp.feature.foo_list.api.model.FooItem

@Composable
fun FooList(
    items: List<FooItem>,
    onLike: (itemId: String) -> Unit
) {
    LazyColumn {
        items(
            items = items,
            key = { item -> item.id } // Best practice: Provides stable keys for efficient recomposition
        ) { item ->
            FooListItem(
                item = item,
                onLike = onLike
            )
        }
    }
}
```