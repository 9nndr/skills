```kotlin
package com.example.fooapp.navigation

import androidx.compose.runtime.Composable
import androidx.navigation.NavHostController
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.navigation
import com.example.fooapp.feature.foo_list.FooListRoute
import kotlinx.serialization.Serializable

@Serializable data object OnboardingGraph
@Serializable data object Welcome
@Serializable data object Permissions
@Serializable data class Account(val email: String?)
@Serializable data object FooList

@Composable
fun AppNavHost(controller: NavHostController) {
    NavHost(controller, startDestination = OnboardingGraph) {
        navigation<OnboardingGraph>(startDestination = Welcome) {
            composable<Welcome> { /* WelcomeScreen(...) */ }
            composable<Permissions> { /* PermissionsScreen(...) */ }
            composable<Account> { /* AccountScreen(...) */ }
        }
        composable<FooList> { FooListRoute(onFooItemClick = {}) }
    }
}
```