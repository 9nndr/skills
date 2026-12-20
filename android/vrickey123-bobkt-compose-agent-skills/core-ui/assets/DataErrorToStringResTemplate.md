```kotlin
package com.example.fooapp.core.ui.error

import androidx.annotation.StringRes
import com.example.fooapp.core.ui.R
import com.example.fooapp.core.utils.AuthError
import com.example.fooapp.core.utils.DataError
import com.example.fooapp.core.utils.RootError

/**
 * Presentation-layer mapper translating typed [DataError.Network] failures
 * into localized Android string resources.
 *
 * Kept in `:core:ui` (never `:core:utils`) so `:core:utils` remains pure JVM Kotlin
 * with zero Android SDK or resource dependencies.
 */
@StringRes
fun DataError.Network.toStringRes(): Int = when (this) {
    DataError.Network.NO_INTERNET -> R.string.error_no_internet
    DataError.Network.REQUEST_TIMEOUT -> R.string.error_timeout
    DataError.Network.UNAUTHORIZED -> R.string.error_invalid_credentials
    DataError.Network.TOO_MANY_REQUESTS -> R.string.error_rate_limited
    DataError.Network.SERVER_ERROR -> R.string.error_server
    DataError.Network.BAD_INPUT -> R.string.error_invalid_input
    DataError.Network.FORBIDDEN,
    DataError.Network.NOT_FOUND,
    DataError.Network.SERIALIZATION,
    DataError.Network.UNKNOWN -> R.string.error_unknown
}

/**
 * Presentation-layer mapper translating typed [DataError.Local] storage failures
 * into localized Android string resources.
 */
@StringRes
fun DataError.Local.toStringRes(): Int = when (this) {
    DataError.Local.DISK_FULL -> R.string.error_disk_full
    DataError.Local.NOT_FOUND -> R.string.error_not_found
    DataError.Local.CORRUPTED -> R.string.error_local_corrupted
}

/**
 * Exhaustive convenience mapper for any [RootError] subtype surfaced to the UI.
 */
@StringRes
fun RootError.toStringRes(): Int = when (this) {
    is DataError.Network -> toStringRes()
    is DataError.Local -> toStringRes()
    is AuthError.Registration -> when (this) {
        AuthError.Registration.EMAIL_TAKEN -> R.string.error_email_taken
        AuthError.Registration.PASSWORD_TOO_WEAK -> R.string.error_password_too_weak
    }
}
```
