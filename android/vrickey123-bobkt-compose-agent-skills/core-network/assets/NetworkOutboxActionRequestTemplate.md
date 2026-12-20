```kotlin
package com.example.fooapp.core.network.model

import kotlinx.serialization.InternalSerializationApi
import kotlinx.serialization.Serializable

@InternalSerializationApi
@Serializable
enum class ActionKind {
    LIKE, UNLIKE, COMMENT
}

@InternalSerializationApi
@Serializable
data class NetworkOutboxActionRequest(
    val actionId: String,
    val kind: ActionKind,
    val payload: String? = null
)
```
