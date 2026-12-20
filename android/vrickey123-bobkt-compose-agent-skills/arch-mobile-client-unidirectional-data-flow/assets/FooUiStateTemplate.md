```kotlin
package com.example.fooapp.feature.foo_list.ui

import androidx.annotation.StringRes
import com.example.fooapp.feature.foo_list.api.model.FooItem

sealed interface FooListUiState {
    data object Loading : FooListUiState
    data class Success(val items: List<FooItem>) : FooListUiState
    data class Error(@StringRes val messageRes: Int) : FooListUiState
}
```
