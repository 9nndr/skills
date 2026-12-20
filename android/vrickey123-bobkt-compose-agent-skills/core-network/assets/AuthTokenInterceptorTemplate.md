```kotlin
package com.example.fooapp.core.network.interceptor

import com.example.fooapp.core.network.auth.AuthTokenManager
import okhttp3.Interceptor
import okhttp3.Response
import javax.inject.Inject
import javax.inject.Singleton

@Singleton
class AuthTokenInterceptor(
    private val tokenProvider: () -> String?
) : Interceptor {

    @Inject
    constructor(authTokenManager: AuthTokenManager) : this({ authTokenManager.getToken() })

    override fun intercept(chain: Interceptor.Chain): Response {
        val originalRequest = chain.request()
        val token = tokenProvider()
        
        val authenticatedRequest = if (!token.isNullOrBlank()) {
            originalRequest.newBuilder()
                .header("Authorization", "Bearer $token")
                .build()
        } else {
            originalRequest
        }
            
        return chain.proceed(authenticatedRequest)
    }
}
```        