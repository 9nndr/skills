package com.example.starter.ui.items

import androidx.compose.ui.text.TextRange
import androidx.compose.ui.text.input.TextFieldValue
import androidx.lifecycle.ViewModel
import androidx.lifecycle.createSavedStateHandle
import androidx.lifecycle.viewModelScope
import androidx.lifecycle.viewmodel.initializer
import androidx.lifecycle.viewmodel.viewModelFactory
import androidx.navigation.toRoute
import com.example.starter.data.ItemRepository
import com.example.starter.domain.ItemRules
import com.example.starter.domain.TitleError
import com.example.starter.ui.container
import com.example.starter.ui.navigation.EditRoute
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

data class ItemEditState(
    val isNew: Boolean,
    val loading: Boolean,
    val title: TextFieldValue = TextFieldValue(),
    val note: TextFieldValue = TextFieldValue(),
    /** Errors show only after the first save attempt, not while the user is still typing. */
    val showErrors: Boolean = false,
    val saving: Boolean = false,
    /** Saved or deleted: the screen closes. */
    val done: Boolean = false,
) {
    val titleError: TitleError? get() = ItemRules.validateTitle(title.text)
}

/** [id] is null for a new item. */
class ItemEditViewModel(
    private val id: Long?,
    private val repository: ItemRepository,
) : ViewModel() {
    private val _state = MutableStateFlow(ItemEditState(isNew = id == null, loading = id != null))
    val state: StateFlow<ItemEditState> = _state.asStateFlow()

    init {
        if (id != null) viewModelScope.launch {
            val item = repository.get(id)
            _state.update {
                if (item == null) it.copy(loading = false, done = true)   // deleted elsewhere
                // Text set by code puts the cursor at the end; a plain String would leave it at the start.
                else it.copy(
                    loading = false,
                    title = TextFieldValue(item.title, TextRange(item.title.length)),
                    note = TextFieldValue(item.note, TextRange(item.note.length)),
                )
            }
        }
    }

    fun onTitleChange(value: TextFieldValue) = _state.update { it.copy(title = value) }

    fun onNoteChange(value: TextFieldValue) = _state.update { it.copy(note = value) }

    fun save() {
        val current = _state.value
        if (current.saving || current.loading) return   // a double tap must not insert twice
        if (current.titleError != null) {
            _state.update { it.copy(showErrors = true) }
            return
        }
        _state.update { it.copy(saving = true) }
        viewModelScope.launch {
            repository.save(id, current.title.text, current.note.text)
            _state.update { it.copy(saving = false, done = true) }
        }
    }

    fun delete() {
        val existing = id ?: return
        viewModelScope.launch {
            repository.delete(existing)
            _state.update { it.copy(done = true) }
        }
    }

    companion object {
        val Factory = viewModelFactory {
            initializer {
                val route = createSavedStateHandle().toRoute<EditRoute>()
                ItemEditViewModel(route.id.takeIf { it != EditRoute.NEW }, container().items)
            }
        }
    }
}
