```kotlin
package com.example.fooapp.core.network.interceptor

import okhttp3.Interceptor
import okhttp3.Request
import okhttp3.Response
import java.io.IOException
import kotlin.math.pow
import kotlin.random.Random

class RetryInterceptor(
    private val maxAttempts: Int = 3,
    private val baseBackoffMs: Long = 1000L,
    private val jitterMs: Long = 500L
) : Interceptor {

    override fun intercept(chain: Interceptor.Chain): Response {
        var attempt = 0
        while (true) {
            val res = runCatching { chain.proceed(chain.request()) }
            
            // If the request is successful and shouldn't be retried (e.g., a 200 OK), return it immediately.
            if (res.isSuccess && !res.getOrNull()!!.shouldRetry()) {
                return res.getOrNull()!!
            }
            
            // If we hit the max attempts or the request method is unsafe to retry, throw the exception.
            if (++attempt >= maxAttempts || !chain.request().isRetryable()) {
                return res.getOrThrow()
            }
            
            // Calculate exponential backoff and add jitter to prevent the install base from synchronizing retries[cite: 5].
            val backoff = (baseBackoffMs * 2.0.pow(attempt.toDouble())).toLong()
            Thread.sleep(backoff + Random.nextLong(0, jitterMs))
        }
    }

    /**
     * Extension to determine if the HTTP method is safe to automatically retry[cite: 5].
     */
    private fun Request.isRetryable(): Boolean {
        // Idempotent methods are inherently safe to retry[cite: 5].
        val idempotentMethods = setOf("GET", "HEAD", "PUT", "DELETE")
        val isIdempotent = method in idempotentMethods
        
        // POSTs carrying an Idempotency-Key (like the outbox does) are safely deduplicated by the server[cite: 5].
        val hasIdempotencyKey = header("Idempotency-Key") != null
        
        return isIdempotent || (method == "POST" && hasIdempotencyKey)
    }

    /**
     * Extension to check for transient infrastructure failures.
     * Note: 4xx errors are permanent domain failures (e.g., bad input, forbidden) and should never be retried[cite: 5].
     */
    private fun Response.shouldRetry(): Boolean {
        return code in 500..599
    }
}
```