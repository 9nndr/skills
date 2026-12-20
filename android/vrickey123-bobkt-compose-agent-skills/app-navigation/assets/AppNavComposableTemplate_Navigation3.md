```kotlin
package com.example.fooapp.navigation

import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Scaffold
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.navigation3.runtime.NavBackStack
import androidx.navigation3.runtime.NavKey
import androidx.navigation3.runtime.entryProvider
import androidx.navigation3.runtime.rememberNavBackStack
import androidx.navigation3.ui.NavDisplay
import com.example.fooapp.feature.foo_detail.FooDetailRoute
import com.example.fooapp.feature.foo_list.FooListRoute
import kotlinx.serialization.Serializable

// Navigation 3 Type-Safe Route Keys (NavKey contract)
@Serializable
data object FooListNavKey : NavKey

@Serializable
data class FooDetailNavKey(val itemId: String) : NavKey

/**
 * Navigation 3 AppNav:
 * - Uses `rememberNavBackStack` for observable state-backed backstack history.
 * - Single root `Scaffold` hosts top/bottom bars without nested scaffold conflicts.
 * - `NavDisplay` coordinates destination rendering decoupled from controller singletons.
 * - `entryProvider` registers typed `entry<T>` content factories.
 */
@Composable
fun AppNav(
    modifier: Modifier = Modifier,
    backStack: NavBackStack<NavKey> = rememberNavBackStack(FooListNavKey),
) {
    Scaffold(
        modifier = modifier,
        bottomBar = { /* AppBottomBar(backStack = backStack) */ },
        snackbarHost = { /* Single shared SnackbarHost */ },
    ) { innerPadding ->
        NavDisplay(
            backStack = backStack,
            modifier = Modifier.padding(innerPadding),
            onBack = { backStack.removeLastOrNull() },
            entryProvider = entryProvider {
                entry<FooListNavKey> {
                    FooListRoute(
                        onFooItemClick = { id ->
                            backStack.add(FooDetailNavKey(itemId = id))
                        }
                    )
                }
                entry<FooDetailNavKey> { key ->
                    FooDetailRoute(
                        itemId = key.itemId,
                        onBackClick = { backStack.removeLastOrNull() }
                    )
                }
            }
        )
    }
}
```