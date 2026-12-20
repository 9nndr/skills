```kotlin
package com.example.fooapp.feature.auth.ui

import androidx.annotation.StringRes
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.fooapp.core.ui.error.toStringRes
import com.example.fooapp.core.utils.Result
import com.example.fooapp.feature.auth.api.repository.AuthRepository
import dagger.hilt.android.lifecycle.HiltViewModel
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import javax.inject.Inject

data class LoginUiState(
    val isLoading: Boolean = false,
    val isLoggedIn: Boolean = false,
    @StringRes val errorMessageRes: Int? = null
)

/**
 * Transactional ViewModel consuming [AuthRepository] and mapping typed [Result.Error]
 * failures to localized string resources via [toStringRes].
 */
@HiltViewModel
class LoginViewModel @Inject constructor(
    private val authRepository: AuthRepository
) : ViewModel() {

    private val _state = MutableStateFlow(LoginUiState())
    val state: StateFlow<LoginUiState> = _state.asStateFlow()

    fun onLoginClick(email: String, password: String) {
        viewModelScope.launch {
            _state.update { it.copy(isLoading = true, errorMessageRes = null) }

            when (val result = authRepository.login(email, password)) {
                is Result.Success -> {
                    _state.update { it.copy(isLoading = false, isLoggedIn = true) }
                }
                is Result.Error -> {
                    val messageRes = result.error.toStringRes()
                    _state.update { it.copy(isLoading = false, errorMessageRes = messageRes) }
                }
            }
        }
    }
}
```
