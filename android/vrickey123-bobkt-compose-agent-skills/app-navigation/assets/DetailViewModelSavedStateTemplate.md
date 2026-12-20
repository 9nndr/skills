```kotlin
package com.example.fooapp.feature.foo_detail.ui

import androidx.lifecycle.SavedStateHandle
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import androidx.navigation.toRoute
import com.example.fooapp.feature.foo_detail.FooDetailUiState
import com.example.fooapp.feature.foo_list.api.repository.FooItemsRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.stateIn
import kotlinx.serialization.Serializable
import javax.inject.Inject

@Serializable
data class FooDetail(val itemId: String)

@HiltViewModel
class FooDetailViewModel @Inject constructor(
    savedStateHandle: SavedStateHandle,
    repo: FooItemsRepository,
) : ViewModel() {
    private val itemId: String = savedStateHandle.toRoute<FooDetail>().itemId
    val state: StateFlow<FooDetailUiState> = repo.observeItem(itemId)
        .map { FooDetailUiState.Success(it) }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), FooDetailUiState.Loading)
}
```