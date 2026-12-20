```kotlin
package com.example.fooapp.navigation

import androidx.navigation.NavController
import androidx.navigation.NavGraph.Companion.findStartDestination
import kotlinx.serialization.Serializable

@Serializable
data object Profile

fun navigateToProfileTab(controller: NavController) {
    // Bottom navigation tab selection: pops backstack, prevents duplicate top destinations, and restores saved state such as on-screen scroll position.
    controller.navigate(Profile) {
        popUpTo(controller.graph.findStartDestination().id) { saveState = true }
        launchSingleTop = true
        restoreState = true
    }
}
```