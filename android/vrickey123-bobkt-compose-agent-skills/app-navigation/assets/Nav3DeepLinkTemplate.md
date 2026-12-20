```kotlin
package com.example.fooapp.navigation.deeplink

import android.content.Intent
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Scaffold
import androidx.compose.ui.Modifier
import androidx.core.net.toUri
import androidx.navigation3.runtime.NavBackStack
import androidx.navigation3.runtime.NavKey
import androidx.navigation3.runtime.deeplink.DeepLinkRequest
import androidx.navigation3.runtime.deeplink.UriDeepLinkMatcher
import androidx.navigation3.runtime.deeplink.invoke
import androidx.navigation3.runtime.entryProvider
import androidx.navigation3.runtime.rememberNavBackStack
import androidx.navigation3.ui.NavDisplay
import com.example.fooapp.feature.foo_detail.FooDetailRoute
import com.example.fooapp.feature.foo_detail.api.FooDetailNavKey
import com.example.fooapp.feature.foo_list.FooListRoute
import com.example.fooapp.feature.foo_list.api.FooListNavKey
import kotlinx.serialization.serializer

/**
 * Google Navigation 3 Type-Safe Deep Link Resolution:
 * 1. Declare `UriDeepLinkMatcher` instances associating URIs with typed `@Serializable` NavKeys.
 * 2. Intercept incoming `Intent` via `DeepLinkRequest(intent)`.
 * 3. Match against registered matchers, selecting the optimal match with `maxOrNull()`.
 * 4. Pass resolved target key into `rememberNavBackStack(startKey)`.
 */
class Nav3DeepLinkActivity : ComponentActivity() {

    // Registered deep link patterns and serializer mappings
    private val deepLinkMatchers: List<UriDeepLinkMatcher<NavKey>> = listOf(
        UriDeepLinkMatcher(
            uri = "https://app.example.com/items".toUri(),
            serializer = serializer<FooListNavKey>()
        ),
        UriDeepLinkMatcher(
            uri = "https://app.example.com/items/{itemId}".toUri(),
            serializer = serializer<FooDetailNavKey>()
        )
    )

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        // Parse deep link request from incoming intent
        val request = DeepLinkRequest(intent)
        val bestMatch = deepLinkMatchers.mapNotNull { matcher -> matcher.match(request) }.maxOrNull()
        val initialKey: NavKey = bestMatch?.key ?: FooListNavKey

        setContent {
            val backStack: NavBackStack<NavKey> = rememberNavBackStack(initialKey)

            Scaffold { innerPadding ->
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
    }
}
```
