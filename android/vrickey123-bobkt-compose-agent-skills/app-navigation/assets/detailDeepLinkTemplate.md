```kotlin
package com.example.fooapp.navigation

import androidx.navigation.NavGraphBuilder
import androidx.navigation.compose.composable
import androidx.navigation.navDeepLink
import androidx.navigation.toRoute
import com.example.fooapp.feature.foo_detail.FooDetailRoute
import kotlinx.serialization.Serializable

@Serializable
data class FooDetail(val itemId: String)

fun NavGraphBuilder.fooDetailDeepLinkDestination(
    onBackClick: () -> Unit
) {
    composable<FooDetail>(
        deepLinks = listOf(navDeepLink { uriPattern = "https://app.example.com/foos/{itemId}" }),
    ) { entry ->
        val detail: FooDetail = entry.toRoute()
        FooDetailRoute(onBackClick = onBackClick)
    }
}
```