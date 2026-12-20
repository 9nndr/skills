```kotlin
package com.example.fooapp.core.network.interceptor

import com.example.fooapp.core.network.auth.AuthTokenManager
import okhttp3.Authenticator
import okhttp3.Request
import okhttp3.Response
import okhttp3.Route
import javax.inject.Inject
import javax.inject.Singleton

/**
 * OkHttp [Authenticator] that handles HTTP 401 Unauthorized responses.
 * Refreshes credentials via [AuthTokenManager] and retries failed requests.
 */
@Singleton
class TokenAuthenticator @Inject constructor(
    private val authTokenManager: AuthTokenManager,
) : Authenticator {

    override fun authenticate(route: Route?, response: Response): Request? {
        // Prevent infinite retry loops if credentials remain invalid
        if (responseCount(response) >= 3) {
            return null
        }

        // Synchronously obtain a refreshed bearer token
        val newToken = authTokenManager.refreshToken() ?: return null

        return response.request.newBuilder()
            .header("Authorization", "Bearer $newToken")
            .build()
    }

    private fun responseCount(response: Response): Int {
        var count = 1
        var prior = response.priorResponse
        while (prior != null) {
            count++
            prior = prior.priorResponse
        }
        return count
    }
}
```
