```kotlin
package com.example.fooapp.core.network.model

import kotlinx.serialization.InternalSerializationApi
import kotlinx.serialization.Serializable

@InternalSerializationApi
@Serializable
data class NetworkItemsPage(
    val items: List<NetworkItem>,
    val nextCursor: String? = null
)
```
