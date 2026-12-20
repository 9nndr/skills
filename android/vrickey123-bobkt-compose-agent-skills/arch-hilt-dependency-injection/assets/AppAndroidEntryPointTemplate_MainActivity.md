```kotlin
package com.example.fooapp

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import com.example.fooapp.navigation.AppNav
import com.example.fooapp.core.design_system.theme.AppTheme
import dagger.hilt.android.AndroidEntryPoint

/**
 * Root application Activity configured with Hilt entry point.
 * Enables edge-to-edge system bars and hosts the single root [AppNav] composable.
 */
@AndroidEntryPoint
class MainActivity : ComponentActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        enableEdgeToEdge()
        super.onCreate(savedInstanceState)
        setContent {
            AppTheme {
                AppNav()
            }
        }
    }
}
```
