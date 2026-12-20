```kotlin
package com.example.fooapp.core.design_system.theme

import androidx.annotation.VisibleForTesting
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable

// Exposed as internal for AppThemeComposeTest to support validating
// exact scheme instances if color tokens are customized.
@VisibleForTesting
internal val DarkColorScheme = darkColorScheme()

@VisibleForTesting
internal val LightColorScheme = lightColorScheme()

@Composable
fun AppTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    content: @Composable () -> Unit
) {
    val colorScheme = if (darkTheme) DarkColorScheme else LightColorScheme
    MaterialTheme(
        colorScheme = colorScheme,
        content = content
    )
}
```
