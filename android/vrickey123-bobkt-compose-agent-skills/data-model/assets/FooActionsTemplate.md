```kotlin
package com.example.fooapp.feature.foo_list.api.model

/**
 * Viewer state, locally optimistic.
 * Represents actions the authenticated user has taken on the item.
 */
data class FooActions(
    val liked: Boolean = false,
)
```
