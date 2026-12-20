```kotlin
package com.example.fooapp.core.network.auth

import javax.inject.Inject
import javax.inject.Singleton

/**
 * Authoritative contract providing authentication credentials for network requests.
 */
interface AuthTokenManager {
    /**
     * Retrieves the current active bearer token, or null if unauthenticated or session is expired.
     */
    fun getToken(): String?

    /**
     * Synchronously refreshes the bearer token and returns the new token, or null if refresh fails.
     */
    fun refreshToken(): String? = null
}

/**
 * Thread-safe in-memory implementation of [AuthTokenManager].
 * Maintains active session state with volatile reads and writes.
 */
@Singleton
class DefaultAuthTokenManager @Inject constructor() : AuthTokenManager {

    @Volatile
    private var token: String? = null

    override fun getToken(): String? = token

    override fun refreshToken(): String? = token

    fun setToken(newToken: String?) {
        token = newToken
    }

    fun clearToken() {
        token = null
    }
}
```
