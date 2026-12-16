package com.example.starter.ui.navigation

import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.runtime.Composable
import androidx.navigation.NavHostController
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import com.example.starter.ui.items.ItemEditScreen
import com.example.starter.ui.items.ItemListScreen
import com.example.starter.ui.settings.SettingsScreen
import kotlinx.serialization.Serializable

// Type-safe routes: the arguments are checked by the compiler, not parsed from strings.
@Serializable
data object ItemsRoute

/** [id] is [NEW] for a new item. Room ids start at 1, so 0 never names a real row. */
@Serializable
data class EditRoute(val id: Long = NEW) {
    companion object {
        const val NEW = 0L
    }
}

@Serializable
data object SettingsRoute

@Composable
fun AppNavHost(navController: NavHostController = rememberNavController()) {
    // Fade the old page out, then the new one in: a plain cross-fade shows both pages at once.
    val fadeOut = fadeOut(tween(durationMillis = 120))
    val fadeIn = fadeIn(tween(durationMillis = 180, delayMillis = 120))
    NavHost(
        navController = navController,
        startDestination = ItemsRoute,
        enterTransition = { fadeIn },
        exitTransition = { fadeOut },
        popEnterTransition = { fadeIn },
        popExitTransition = { fadeOut },
    ) {
        composable<ItemsRoute> {
            ItemListScreen(
                onAdd = { navController.navigate(EditRoute()) },
                onOpen = { id -> navController.navigate(EditRoute(id)) },
                onSettings = { navController.navigate(SettingsRoute) },
            )
        }
        composable<EditRoute> {
            ItemEditScreen(onDone = { navController.popBackStack(ItemsRoute, inclusive = false) })
        }
        composable<SettingsRoute> {
            SettingsScreen(onBack = { navController.popBackStack() })
        }
    }
}
