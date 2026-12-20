```kotlin
// ============================================================================
// 1. Core Navigation Primitives (:core:navigation or :app)
// ============================================================================
package com.example.fooapp.core.navigation

import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.snapshots.SnapshotStateList
import androidx.navigation3.runtime.EntryProviderScope
import dagger.hilt.android.scopes.ActivityRetainedScoped

/**
 * Type alias representing a modular feature contribution to the Navigation 3 entryProvider.
 * Each feature module registers typed destinations into this scope via Hilt multibindings.
 */
typealias EntryProviderInstaller = EntryProviderScope<Any>.() -> Unit

/**
 * Retained navigation state holder managing the multi-module backstack.
 * Decouples individual feature modules from knowing the root Activity or NavDisplay instance.
 */
@ActivityRetainedScoped
class Navigator(startDestination: Any) {
    val backStack: SnapshotStateList<Any> = mutableStateListOf(startDestination)

    fun goTo(destination: Any) {
        backStack.add(destination)
    }

    fun goBack(): Boolean {
        return backStack.removeLastOrNull() != null
    }
}

// ============================================================================
// 2. Feature Module Hilt Contribution (:feature:foo-list)
// ============================================================================
package com.example.fooapp.feature.foo_list.di

import com.example.fooapp.core.navigation.EntryProviderInstaller
import com.example.fooapp.core.navigation.Navigator
import com.example.fooapp.feature.foo_detail.api.FooDetailNavKey
import com.example.fooapp.feature.foo_list.FooListRoute
import com.example.fooapp.feature.foo_list.api.FooListNavKey
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.components.ActivityRetainedComponent
import dagger.multibindings.IntoSet

@Module
@InstallIn(ActivityRetainedComponent::class)
object FooListNavigationModule {

    @IntoSet
    @Provides
    fun provideFooListEntryInstaller(navigator: Navigator): EntryProviderInstaller = {
        entry<FooListNavKey> {
            FooListRoute(
                onFooItemClick = { itemId ->
                    navigator.goTo(FooDetailNavKey(itemId = itemId))
                }
            )
        }
    }
}

// ============================================================================
// 3. Root App Navigation Orchestrator (:app)
// ============================================================================
package com.example.fooapp.navigation

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Scaffold
import androidx.compose.ui.Modifier
import androidx.navigation3.runtime.entryProvider
import androidx.navigation3.ui.NavDisplay
import com.example.fooapp.core.navigation.EntryProviderInstaller
import com.example.fooapp.core.navigation.Navigator
import com.example.fooapp.feature.foo_list.api.FooListNavKey
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.AndroidEntryPoint
import dagger.hilt.android.components.ActivityRetainedComponent
import dagger.hilt.android.scopes.ActivityRetainedScoped
import javax.inject.Inject

@Module
@InstallIn(ActivityRetainedComponent::class)
object AppNavigationModule {

    @Provides
    @ActivityRetainedScoped
    fun provideNavigator(): Navigator = Navigator(startDestination = FooListNavKey)
}

@AndroidEntryPoint
class MainActivity : ComponentActivity() {

    @Inject
    lateinit var navigator: Navigator

    @Inject
    lateinit var entryProviderInstallers: Set<@JvmSuppressWildcards EntryProviderInstaller>

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            Scaffold { innerPadding ->
                NavDisplay(
                    backStack = navigator.backStack,
                    modifier = Modifier.padding(innerPadding),
                    onBack = { navigator.goBack() },
                    entryProvider = entryProvider {
                        entryProviderInstallers.forEach { installer -> this.installer() }
                    }
                )
            }
        }
    }
}
```
