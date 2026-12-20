# AppNav Composable (App)

The `AppNav` composable is the root navigation container and orchestrator. It owns the application's single root `Scaffold`, coordinates the backstack via `NavHost`, and resolves type-safe `@Serializable` destinations across feature boundaries.

---

## Component Overview

| Attribute | Specification |
| :--- | :--- |
| **Layer & Scope** | Presentation & Navigation (`:app`, `:feature:*`) |
| **Primary API** | `NavDisplay`, `rememberNavBackStack`, `NavKey`, `entryProvider` |
| **Key Collaborators** | `Navigator`, `EntryProviderInstaller`, `SavedStateHandle`, Hilt |

---

## Public API

| Composable / Component | Parameters | Return Type | Concurrency / Dispatcher | Description |
| :--- | :--- | :--- | :--- | :--- |
| `AppNav` | `navController: NavHostController = rememberNavController()` | `Unit` | `@Composable` (Main) | Root container hosting single `Scaffold`, bottom navigation bar, and feature `NavHost`. |
| `FooList` | None | `data object` | Pure Object | Type-safe `@Serializable` destination route representing the main item list. |
| `FooDetail` | `itemId: String` | `data class` | Pure Data Class | Type-safe `@Serializable` destination route passing required entity identifier. |

---

## Data Models & Schema

### Navigation Destinations (`Type-Safe Routes`)
*`@Serializable` models defining the compile-time verified routing table.*

| Destination | Kotlin Type | Required Arguments | Default Value | Description |
| :--- | :--- | :--- | :--- | :--- |
| `FooList` | `@Serializable data object` | None | — | Start destination representing the feed/list feature. |
| `FooDetail` | `@Serializable data class` | `itemId: String` | — | Detail destination parameterizing the selected item ID for cache hydration. |

---

## Screen Navigation & Composable Architecture: Route vs Screen

When building composable destinations in Navigation (both Navigation Compose and Navigation 3), composables must separate state management and routing from visual rendering.

### Naming Conventions: Google Now in Android vs Return Zero

To prevent confusion between Android architecture conventions, this library adopts the **Google Now in Android (NiA)** pattern while recognizing the **Return Zero** equivalents:

| Responsibility | Google Now in Android (Adopted) | Return Zero Equivalent | Purpose / Implementation Details |
| :--- | :--- | :--- | :--- |
| **Type-Safe Route Definition** | `@Serializable data object FooListRoute`<br/>`@Serializable data class FooDetailRoute(val id: String)` | `Destination.FooList`<br/>`Destination.FooDetail(val id: String)` | Used in Navigation graph routing table (`NavGraph` or `NavDisplay`). |
| **Stateful Route Composable** | `FooListRoute(...)`<br/>`FooDetailRoute(...)` | `FooListScreen(vm = hiltViewModel())`<br/>`FooDetailScreen(vm = hiltViewModel())` | Injects `ViewModel` via Hilt, collects `UiState` with lifecycle awareness (`collectAsStateWithLifecycle`), and hoists navigation callbacks. |
| **Stateless Screen Composable** | `FooListScreen(...)`<br/>`FooDetailScreen(...)` | `FooListContent(...)`<br/>`FooDetailContent(...)` | Pure function of immutable `UiState` and event lambdas (`(String) -> Unit`). Has zero ViewModel dependency; fully renderable in `@Preview`. |
| **List / Row Composables** | `FooList(...)`, `FooListItemCard(...)` | `FooList(...)`, `FooListItem(...)` | Recomposition-scoped child composables with stable keys. |

### Architectural Recommendation: Adopt Google Now in Android Pattern
We adopt the **Google Now in Android (`*Route` / `*Screen`)** convention across this skill library for the following architectural reasons:
1. **Navigation 3 Compatibility**: Navigation 3 decouples navigation state from rendering. Having an explicit `*Route` composable serves as the dedicated entry point into the navigation backstack entry, while the `*Screen` remains pure and reusable across different display containers (e.g., adaptive two-pane layouts or dialogs).
2. **First-Class Compose Previews**: Isolating the `*Screen` composable without any `@HiltViewModel` or Android framework state holder allows instant rendering in Android Studio `@Preview`s and seamless screenshot/paparazzi testing.
3. **Clarity for Agents & Engineers**: Distinguishing between `FooListRoute` (the navigation destination wired to DI) and `FooListScreen` (the visual UI component) eliminates ambiguity during AI code generation and automated code reviews.

### Single Root Scaffold
* Feature screens (e.g. `FooListScreen`, `FooDetailScreen`) must **never** define internal nested `Scaffold` composables.
* A single root `Scaffold` lives at the navigation root (`AppNav`), managing top app bars, bottom navigation bars, snackbars, and window insets without double-padding bugs.

---

## Google Navigation 3 Architecture

Google Navigation 3 (`androidx.navigation3`) introduces a decoupled, observable architecture that treats the backstack as standard observable state rather than an opaque controller-managed runtime.

### Architectural Pillars

1. **Explicit, Observable Backstack (`NavBackStack<NavKey>`)**:
   - Navigation state is held in an observable collection via `rememberNavBackStack(startRoute)` or `SnapshotStateList<Any>`.
   - Navigating forward is `backStack.add(destination)`.
   - Navigating back is `backStack.removeLastOrNull()`.
   - Backstack state can be saved, restored, inspected, and tested as pure Kotlin state without mocking `NavController`.

2. **Decoupled Visual Rendering (`NavDisplay`)**:
   - `NavDisplay` is a pure Composable that takes the current backstack and an `entryProvider`.
   - Visual transitions and scene decorators (such as two-pane adaptive layouts or dialogs) operate directly on backstack entries.

3. **Modular Feature Multi-Bindings (Hilt `EntryProviderInstaller`)**:
   - Feature modules (`:feature:foo-list`, `:feature:foo-detail`) do not depend on each other or have direct visibility into the root navigation graph.
   - Core provides `typealias EntryProviderInstaller = EntryProviderScope<Any>.() -> Unit`.
   - Feature modules contribute routes using Dagger/Hilt multibindings:
     ```kotlin
     @Module
     @InstallIn(ActivityRetainedComponent::class)
     object FooListNavigationModule {
         @IntoSet
         @Provides
         fun provideFooListEntryInstaller(navigator: Navigator): EntryProviderInstaller = {
             entry<FooListNavKey> {
                 FooListRoute(onFooItemClick = { id -> navigator.goTo(FooDetailNavKey(id)) })
             }
         }
     }
     ```
   - The root `:app` module injects `Set<@JvmSuppressWildcards EntryProviderInstaller>` and compiles the complete `entryProvider` dynamically.

4. **Type-Safe Deep Linking (`UriDeepLinkMatcher` & `DeepLinkRequest`)**:
   - Static and parameterized URIs are bound directly to typed `@Serializable` `NavKey`s via `UriDeepLinkMatcher(uri.toUri(), serializer<T>())`.
   - Incoming `Intent`s are parsed into `DeepLinkRequest(intent)`, matched with `matcher.match(request)`, and resolved into the initial backstack state.

### Comparison: Jetpack Navigation 2 vs Google Navigation 3

| Architectural Concern | Jetpack Navigation 2 (Compose) | Google Navigation 3 (`androidx.navigation3`) |
| :--- | :--- | :--- |
| **State Ownership** | Internal `NavController` state machine (black-box) | Explicit `NavBackStack<NavKey>` / `SnapshotStateList` |
| **Root Composable** | `NavHost(navController, startDestination)` | `NavDisplay(backStack, onBack, entryProvider)` |
| **Route Typing** | `@Serializable` classes / objects | `@Serializable` classes / objects implementing `NavKey` |
| **Modular Decoupling** | Subgraph extension functions (`NavGraphBuilder.fooGraph()`) | Hilt multibindings (`@IntoSet EntryProviderInstaller`) |
| **Deep Link Resolution** | `navDeepLink { uriPattern = "..." }` inside `NavHost` | Standalone `UriDeepLinkMatcher` + `DeepLinkRequest` |
| **Backstack Manipulation** | Imperative `navController.navigate()`, `popBackStack()` | Declarative list operations (`add()`, `removeLastOrNull()`) |
| **Testability** | Requires `TestNavHostController` or shadow instrumentation | Pure unit testable state lists (`SnapshotStateList<Any>`) |

---

## Anti-Patterns & Pitfalls

| Anti-Pattern | Why It Fails | Canonical Remediation |
| :--- | :--- | :--- |
| **Passing NavController into Screens** | Couples UI composables to navigation runtime, breaking `@Preview` and unit testing. | Hoist navigation to lambda callbacks (`onFooItemClick: (String) -> Unit`). |
| **Hardcoded String Routes** | Prone to typos, breaking refactors, and runtime crashes during argument parsing. | Use Kotlin Serialization type-safe routes (`@Serializable data class FooDetail(...)`). |
| **Nested Scaffolds in Screens** | Introduces duplicate insets, conflicting padding, and overlapping bars. | Keep a single root `Scaffold` in `AppNav` and pass `contentPadding`. |
| **Fetching Arguments Inside Children** | Tightly couples child composables to navigation backstack. | Extract arguments in ViewModel via `SavedStateHandle` or at `*Route` boundary. |
| **Tight Cross-Feature Graph Coupling** | `:feature:foo-list` importing `:feature:foo-detail` breaks Clean Architecture modularity. | Use Hilt multibinding `EntryProviderInstaller` with decoupled `Navigator`. |
| **Orphan Feature UI Modules** | Omitting a feature UI module's NavGraph entry from `AppNavHost` makes its screens unreachable. | Register every feature UI module as a nested NavGraph in `AppNavHost` following `NavHostNestedNavGraphTemplate.md`. |

## Implementation Patterns & Templates
- [AppNavComposableTemplate_Navigation2.md](../assets/AppNavComposableTemplate_Navigation2.md)
- [AppNavComposableTemplate_Navigation3.md](../assets/AppNavComposableTemplate_Navigation3.md)
- [AppNavComposableTemplate_Scaffold.md](../assets/AppNavComposableTemplate_Scaffold.md)
- [bottomNavLaunchSingleTopRestoreStateTemplate.md](../assets/bottomNavLaunchSingleTopRestoreStateTemplate.md)
- [detailDeepLinkTemplate.md](../assets/detailDeepLinkTemplate.md)
- [DetailViewModelSavedStateTemplate.md](../assets/DetailViewModelSavedStateTemplate.md)
- [NavHostNestedNavGraphTemplate.md](../assets/NavHostNestedNavGraphTemplate.md)
- [Nav3ModularHiltInstallerTemplate.md](../assets/Nav3ModularHiltInstallerTemplate.md)
- [Nav3DeepLinkTemplate.md](../assets/Nav3DeepLinkTemplate.md)

## References
- [documentation.md](../../ui-screen/references/documentation.md)
- [documentation.md](../../ui-viewmodel/references/documentation.md)
- [documentation.md](../../arch-mobile-client-unidirectional-data-flow/references/documentation.md)
- [documentation.md](../../arch-hilt-dependency-injection/references/documentation.md)

## Documentation Web Links
- https://returnzero.dev/study/mobile/concepts/navigation
- https://returnzero.dev/study/mobile/concepts/state-management#state-hoisting-in-practice
- https://developer.android.com/guide/navigation/navigation-3
- https://developer.android.com/topic/architecture/ui-layer/state-production#state-holders
- https://developer.android.com/develop/ui/compose/state-hoisting#stateful-vs-stateless
- https://github.com/android/nowinandroid/blob/main/feature/foryou/src/main/kotlin/com/google/samples/apps/nowinandroid/feature/foryou/ForYouScreen.kt
- https://github.com/android/nav3-recipes

## Dependencies
- `androidx.navigation:navigation-compose`
- `androidx.navigation3:navigation3-runtime`
- `androidx.navigation3:navigation3-ui`
- `org.jetbrains.kotlinx:kotlinx-serialization-json`
- `com.google.dagger:hilt-android`