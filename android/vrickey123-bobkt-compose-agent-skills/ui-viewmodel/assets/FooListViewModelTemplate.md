```kotlin
package com.example.fooapp.feature.foo_list.ui

import androidx.annotation.StringRes
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.fooapp.core.ui.error.toStringRes
import com.example.fooapp.core.utils.Result
import com.example.fooapp.feature.foo_list.api.model.FooActionKind
import com.example.fooapp.feature.foo_list.api.model.FooItem
import com.example.fooapp.feature.foo_list.api.usecase.ObserveFooItemsUseCase
import com.example.fooapp.feature.foo_list.api.usecase.PerformFooActionUseCase
import com.example.fooapp.feature.foo_list.api.usecase.RefreshFooItemsUseCase
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.flow.onStart
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import java.util.UUID
import javax.inject.Inject

data class UserMessage(
    val id: Long = UUID.randomUUID().mostSignificantBits,
    @StringRes val messageResId: Int,
)

sealed interface FooListUiState {
    data object Loading : FooListUiState
    data class Success(
        val items: List<FooItem>,
        val snackbarMessage: UserMessage? = null,
    ) : FooListUiState
    data class Error(@StringRes val messageRes: Int) : FooListUiState
}

/**
 * MVVM List ViewModel (without pull-to-refresh).
 * Triggers a one-shot initial refresh lazily on first UI subscription via [onStart]
 * without blocking cached Room emissions, combines transient errors as state via [UserMessage],
 * and maps typed [Result] failures via [toStringRes].
 */
@HiltViewModel
class FooListViewModel @Inject constructor(
    observeFooItems: ObserveFooItemsUseCase,
    private val refreshFooItems: RefreshFooItemsUseCase,
    private val performFooAction: PerformFooActionUseCase,
) : ViewModel() {

    private var initialRefresh = true
    private val _userMessage = MutableStateFlow<UserMessage?>(null)

    val uiState: StateFlow<FooListUiState> = combine(
        observeFooItems(),
        _userMessage,
    ) { result, userMessage ->
        when (result) {
            is Result.Success -> {
                if (result.data.isEmpty() && userMessage != null) {
                    FooListUiState.Error(userMessage.messageResId)
                } else {
                    FooListUiState.Success(
                        items = result.data,
                        snackbarMessage = userMessage,
                    )
                }
            }
            is Result.Error -> FooListUiState.Error(
                userMessage?.messageResId ?: result.error.toStringRes()
            )
        }
    }
        .onStart {
            if (initialRefresh) {
                initialRefresh = false
                viewModelScope.launch {
                    when (val result = refreshFooItems()) {
                        is Result.Success -> _userMessage.value = null
                        is Result.Error -> _userMessage.value = UserMessage(
                            messageResId = result.error.toStringRes()
                        )
                    }
                }
            }
        }
        .stateIn(
            scope = viewModelScope,
            started = SharingStarted.WhileSubscribed(5_000),
            initialValue = FooListUiState.Loading,
        )

    fun onLike(itemId: String) {
        viewModelScope.launch {
            when (val result = performFooAction(itemId, FooActionKind.LIKE)) {
                is Result.Success -> Unit
                is Result.Error -> _userMessage.value = UserMessage(
                    messageResId = result.error.toStringRes()
                )
            }
        }
    }

    fun onSnackbarMessageShown(messageId: Long) {
        _userMessage.update { current -> if (current?.id == messageId) null else current }
    }
}
```
