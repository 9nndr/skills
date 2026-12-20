```kotlin
package com.example.fooapp.feature.foo_list

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.fooapp.core.ui.error.toStringRes
import com.example.fooapp.core.utils.Result
import com.example.fooapp.feature.foo_list.api.model.FooActionKind
import com.example.fooapp.feature.foo_list.api.usecase.ObserveFooItemsUseCase
import com.example.fooapp.feature.foo_list.api.usecase.PerformFooActionUseCase
import com.example.fooapp.feature.foo_list.api.usecase.RefreshFooItemsUseCase
import com.example.fooapp.feature.foo_list.ui.FooListUiState
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.SharingStarted.Companion.WhileSubscribed
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.onStart
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class FooListViewModel @Inject constructor(
    observeFooItems: ObserveFooItemsUseCase,
    private val refreshFooItems: RefreshFooItemsUseCase,
    private val performFooAction: PerformFooActionUseCase,
) : ViewModel() {
    private var initialRefresh = true

    val uiState: StateFlow<FooListUiState> = observeFooItems()
        .map { result ->
            when (result) {
                is Result.Success -> FooListUiState.Success(result.data)
                is Result.Error -> FooListUiState.Error(result.error.toStringRes())
            }
        }
        .onStart {
            if (initialRefresh) {
                initialRefresh = false
                viewModelScope.launch { refreshFooItems() }
            }
        }
        .stateIn(
            scope = viewModelScope,
            started = WhileSubscribed(5_000),
            initialValue = FooListUiState.Loading
        )

    fun onLike(itemId: String) {
        viewModelScope.launch { performFooAction(itemId, FooActionKind.LIKE) }
    }
}
```
