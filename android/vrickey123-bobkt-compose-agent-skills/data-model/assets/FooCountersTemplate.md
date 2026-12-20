```kotlin
package com.example.fooapp.feature.foo_list.api.model

/**
 * Server-side counters, eventually consistent.
 */
data class FooCounters(
    val likes: Int = 0,
    val comments: Int = 0,
)
```
