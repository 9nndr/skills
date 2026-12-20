```kotlin
package com.example.fooapp.core.utils

/**
 * Typed domain errors translated from low-level infrastructure failures.
 * This ensures ViewModels and UseCases match against concrete domain events
 * rather than parsing generic Exceptions or HTTP codes.
 */
sealed interface DataError : RootError {

    enum class Network : DataError {
        NO_INTERNET,
        REQUEST_TIMEOUT,
        UNAUTHORIZED,
        FORBIDDEN,
        NOT_FOUND,
        TOO_MANY_REQUESTS,
        SERVER_ERROR,
        SERIALIZATION,
        BAD_INPUT,
        UNKNOWN
    }

    enum class Local : DataError {
        DISK_FULL,
        NOT_FOUND,
        CORRUPTED
    }
}

/**
 * Example of an extended error tree for modular domains.
 */
sealed interface AuthError : RootError {
    enum class Registration : AuthError {
        EMAIL_TAKEN,
        PASSWORD_TOO_WEAK
    }
}
```
