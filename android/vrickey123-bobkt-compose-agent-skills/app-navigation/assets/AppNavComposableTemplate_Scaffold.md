```kotlin
package com.example.fooapp.navigation

import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Scaffold
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.navigation.NavBackStackEntry
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.navigation.compose.rememberNavController
import com.example.fooapp.feature.foo_detail.FooDetailRoute
import com.example.fooapp.feature.foo_list.FooListRoute
import kotlinx.serialization.Serializable

@Serializable
data object FooList

@Serializable
data class FooDetail(val itemId: String)

@Composable
fun AppNav() {
    val controller = rememberNavController()
    val currentEntry by controller.currentBackStackEntryAsState()
 
    Scaffold(
        bottomBar = { /* AppBottomBar(currentEntry, onTabClick = { ... }) */ },
        snackbarHost = { /* SnackbarHost used by all screens */ },
    ) { padding ->
        NavHost(controller, startDestination = FooList, modifier = Modifier.padding(padding)) {
            composable<FooList> { FooListRoute(onFooItemClick = { id -> controller.navigate(FooDetail(id)) }) }
            composable<FooDetail> { FooDetailRoute(onBackClick = { controller.popBackStack() }) }
        }
    }
}
```