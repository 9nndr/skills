```kotlin
// =========================================================================
// 1. Domain Contract & Model (:feature:auth-api)
// =========================================================================
package com.example.fooapp.feature.auth.api.model

data class User(
    val id: String,
    val email: String,
    val displayName: String
)
```

```kotlin
package com.example.fooapp.feature.auth.api.repository

import com.example.fooapp.core.utils.DataError
import com.example.fooapp.core.utils.Result
import com.example.fooapp.feature.auth.api.model.User

/**
 * Transactional repository contract for authentication flows.
 * Returns typed [DataError.Network] failures wrapped in [Result] instead of throwing exceptions.
 * Uses Option 1 (`Result<Unit, DataError.Network>`) directly for side-effecting calls.
 */
interface AuthRepository {
    suspend fun login(email: String, password: String): Result<User, DataError.Network>
    suspend fun logout(): Result<Unit, DataError.Network>
}
```

```kotlin
// =========================================================================
// 2. Network API & DTOs (:core:network or :feature:auth-data)
// =========================================================================
package com.example.fooapp.feature.auth.data.remote

import com.example.fooapp.feature.auth.api.model.User
import kotlinx.serialization.Serializable
import retrofit2.Response
import retrofit2.http.Body
import retrofit2.http.POST

@Serializable
data class LoginRequest(
    val email: String,
    val password: String
)

@Serializable
data class UserDto(
    val id: String,
    val email: String,
    val displayName: String
) {
    fun toDomainUser(): User = User(
        id = id,
        email = email,
        displayName = displayName
    )
}

interface AuthApi {
    @POST("v1/auth/login")
    suspend fun login(@Body request: LoginRequest): Response<UserDto>

    @POST("v1/auth/logout")
    suspend fun logout(): Response<Unit>
}
```

```kotlin
// =========================================================================
// 3. Data Implementation (:feature:auth-data)
// =========================================================================
package com.example.fooapp.feature.auth.data.repository

import com.example.fooapp.core.network.util.safeNetworkCall
import com.example.fooapp.core.utils.DataError
import com.example.fooapp.core.utils.Result
import com.example.fooapp.feature.auth.api.model.User
import com.example.fooapp.feature.auth.api.repository.AuthRepository
import com.example.fooapp.feature.auth.data.remote.AuthApi
import com.example.fooapp.feature.auth.data.remote.LoginRequest
import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.withContext
import javax.inject.Inject

/**
 * Repository implementation owning error translation at the network boundary
 * via [safeNetworkCall]. Never leaks Retrofit [retrofit2.Response] or [retrofit2.HttpException]
 * to domain or presentation layers.
 */
class AuthRepositoryImpl @Inject constructor(
    private val api: AuthApi,
    private val dispatcher: CoroutineDispatcher
) : AuthRepository {

    override suspend fun login(
        email: String,
        password: String
    ): Result<User, DataError.Network> = withContext(dispatcher) {
        when (val result = safeNetworkCall { api.login(LoginRequest(email, password)) }) {
            is Result.Success -> Result.Success(result.data.toDomainUser())
            is Result.Error -> Result.Error(result.error)
        }
    }

    override suspend fun logout(): Result<Unit, DataError.Network> = withContext(dispatcher) {
        safeNetworkCall { api.logout() }
    }
}
```
