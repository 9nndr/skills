```kotlin
package com.example.fooapp.feature.foo_detail.ui

import androidx.annotation.StringRes
import androidx.lifecycle.SavedStateHandle
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.fooapp.core.ui.error.toStringRes
import com.example.fooapp.core.utils.Result
import com.example.fooapp.feature.foo_detail.api.model.FooItemDetail
import com.example.fooapp.feature.foo_detail.api.usecase.GetFooItemDetailUseCase
import com.example.fooapp.feature.foo_list.api.model.FooActionKind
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

sealed interface FooDetailUiState {
    data object Loading : FooDetailUiState
    data class Success(
        val fooItemDetail: FooItemDetail,
        val snackbarMessage: UserMessage? = null,
    ) : FooDetailUiState
    data class Error(@StringRes val messageRes: Int) : FooDetailUiState
}

/**
 * Pattern 1 Detail ViewModel (Shared Item Model).
 * Triggers a one-shot initial refresh lazily on first UI subscription via [onStart]
 * without blocking cached Room emissions, combines transient errors as state via [UserMessage],
 * and maps typed [Result] failures via [toStringRes].
 */
@HiltViewModel
class FooDetailViewModel @Inject constructor(
    savedStateHandle: SavedStateHandle,
    getFooItemDetailUseCase: GetFooItemDetailUseCase,
    private val refreshFooItemsUseCase: RefreshFooItemsUseCase,
    private val performFooActionUseCase: PerformFooActionUseCase
) : ViewModel() {

    // Extract itemId passed via navigation arguments or deep link
    private val itemId: String = checkNotNull(savedStateHandle["itemId"]) {
        "itemId navigation argument missing"
    }

    private var initialRefresh = true
    private val _userMessage = MutableStateFlow<UserMessage?>(null)

    val uiState: StateFlow<FooDetailUiState> = combine(
        getFooItemDetailUseCase(itemId),
        _userMessage
    ) { dbResult, userMessage ->
        when (dbResult) {
            is Result.Success -> FooDetailUiState.Success(
                fooItemDetail = dbResult.data,
                snackbarMessage = userMessage,
            )
            is Result.Error -> FooDetailUiState.Error(
                userMessage?.messageResId ?: dbResult.error.toStringRes()
            )
        }
    }
        .onStart {
            if (initialRefresh) {
                initialRefresh = false
                viewModelScope.launch {
                    when (val result = refreshFooItemsUseCase()) {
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
            initialValue = FooDetailUiState.Loading
        )

    fun onLikeClicked() {
        viewModelScope.launch {
            when (val result = performFooActionUseCase(itemId = itemId, kind = FooActionKind.LIKE)) {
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
