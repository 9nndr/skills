package com.example.starter.ui.items

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import androidx.lifecycle.viewmodel.initializer
import androidx.lifecycle.viewmodel.viewModelFactory
import com.example.starter.data.ItemRepository
import com.example.starter.domain.Item
import com.example.starter.ui.container
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.stateIn

data class ItemListState(
    val loading: Boolean = true,
    val items: List<Item> = emptyList(),
)

class ItemListViewModel(repository: ItemRepository) : ViewModel() {
    val state: StateFlow<ItemListState> = repository.items
        .map { ItemListState(loading = false, items = it) }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), ItemListState())

    companion object {
        val Factory = viewModelFactory {
            initializer { ItemListViewModel(container().items) }
        }
    }
}
