```kotlin
package com.example.fooapp.core.network.util

import com.example.fooapp.core.utils.DataError
import com.example.fooapp.core.utils.Result
import kotlinx.coroutines.CancellationException
import kotlinx.serialization.SerializationException
import retrofit2.HttpException
import retrofit2.Response
import java.net.SocketTimeoutException
import java.net.UnknownHostException
import java.nio.channels.UnresolvedAddressException

/**
 * Executes a Retrofit [Response]-returning network call and translates transport,
 * serialization, and HTTP status failures into typed [DataError.Network] domain models
 * inside a custom [Result].
 *
 * Always rethrows [CancellationException] to preserve structured concurrency.
 */
suspend inline fun <T> safeNetworkCall(
    crossinline execute: suspend () -> Response<T>
): Result<T, DataError.Network> {
    val response = try {
        execute()
    } catch (e: CancellationException) {
        throw e // Never swallow coroutine cancellation
    } catch (e: Exception) {
        return Result.Error(mapExceptionToDataError(e))
    }

    return if (response.isSuccessful) {
        val body = response.body()
        if (body != null) Result.Success(body)
        else Result.Error(DataError.Network.UNKNOWN)
    } else {
        Result.Error(mapHttpStatusToDataError(response.code()))
    }
}

/**
 * Variant for data sources that return decoded DTOs directly and signal HTTP
 * failures via [HttpException].
 *
 * Intentionally non-`inline` so [HttpException] remains encapsulated inside `:core:network`
 * and callers in `:feature:*-data` do not need Retrofit on their compile classpath.
 */
suspend fun <T> safeRemoteCall(
    execute: suspend () -> T
): Result<T, DataError.Network> {
    return try {
        Result.Success(execute())
    } catch (e: CancellationException) {
        throw e // Never swallow coroutine cancellation
    } catch (e: HttpException) {
        Result.Error(mapHttpStatusToDataError(e.code()))
    } catch (e: Exception) {
        Result.Error(mapExceptionToDataError(e))
    }
}

@PublishedApi
internal fun mapHttpStatusToDataError(code: Int): DataError.Network = when (code) {
    400 -> DataError.Network.BAD_INPUT
    401 -> DataError.Network.UNAUTHORIZED
    403 -> DataError.Network.FORBIDDEN
    404 -> DataError.Network.NOT_FOUND
    408 -> DataError.Network.REQUEST_TIMEOUT
    429 -> DataError.Network.TOO_MANY_REQUESTS
    in 500..599 -> DataError.Network.SERVER_ERROR
    else -> DataError.Network.UNKNOWN
}

@PublishedApi
internal fun mapExceptionToDataError(e: Exception): DataError.Network = when (e) {
    is UnresolvedAddressException,
    is UnknownHostException -> DataError.Network.NO_INTERNET
    is SocketTimeoutException -> DataError.Network.REQUEST_TIMEOUT
    is SerializationException -> DataError.Network.SERIALIZATION
    else -> DataError.Network.UNKNOWN
}
```
