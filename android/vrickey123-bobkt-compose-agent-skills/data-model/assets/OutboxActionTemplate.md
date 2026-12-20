```kotlin
package com.example.fooapp.feature.foo_list.api.model

import kotlinx.datetime.Clock
import kotlinx.datetime.Instant

data class OutboxAction(
    val id: String,
    val itemId: String,
    val kind: FooActionKind,
    val payload: String? = null,
    val state: ActionState,
    val createdAt: Instant = Clock.System.now()
)
```