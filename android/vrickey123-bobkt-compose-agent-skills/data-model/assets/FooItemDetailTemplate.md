```kotlin
package com.example.fooapp.feature.foo_detail.api.model

import com.example.fooapp.feature.foo_list.api.model.Comment
import com.example.fooapp.feature.foo_list.api.model.FooItem

data class FooItemDetail(
    val item: FooItem,
    val comments: List<Comment> = emptyList()
)
```
