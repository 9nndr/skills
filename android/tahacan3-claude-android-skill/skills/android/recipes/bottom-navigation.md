# Top-level tabs (bottom bar, rail on tablets)

Two to five top-level destinations. `NavigationSuiteScaffold` shows a bottom bar on phones, a navigation rail on
medium widths and a drawer on large screens, from the window size, not the device type (`references/compose-ui.md`).

## Dependency

```toml
# libs.versions.toml, version from the Compose BOM
androidx-compose-material3-adaptive-navigation-suite = { group = "androidx.compose.material3", name = "material3-adaptive-navigation-suite" }
```

`implementation(libs.androidx.compose.material3.adaptive.navigation.suite)`

## 1. Describe the tabs

```kotlin
// ui/navigation/TopLevel.kt
enum class TopLevel(val route: Any, @StringRes val label: Int, val icon: ImageVector) {
    ITEMS(ItemsRoute, R.string.tab_items, Icons.Outlined.Checklist),
    SETTINGS(SettingsRoute, R.string.tab_settings, Icons.Outlined.Settings),
}
```

## 2. Scaffold around the NavHost

```kotlin
@Composable
fun AppScaffold() {
    val navController = rememberNavController()
    val entry by navController.currentBackStackEntryAsState()
    val destination = entry?.destination
    // Show the bar only on top-level screens; a detail or edit screen gets the whole height.
    val onTopLevel = TopLevel.entries.any { tab -> destination?.hasRoute(tab.route::class) == true }

    NavigationSuiteScaffold(
        layoutType = if (onTopLevel) NavigationSuiteScaffoldDefaults.calculateFromAdaptiveInfo(currentWindowAdaptiveInfo())
            else NavigationSuiteType.None,
        navigationSuiteItems = {
            TopLevel.entries.forEach { tab ->
                item(
                    selected = destination?.hierarchy?.any { it.hasRoute(tab.route::class) } == true,
                    onClick = {
                        navController.navigate(tab.route) {
                            // One copy of each tab on the stack; each tab keeps its scroll and state.
                            popUpTo(navController.graph.findStartDestination().id) { saveState = true }
                            launchSingleTop = true
                            restoreState = true
                        }
                    },
                    icon = { Icon(tab.icon, contentDescription = null) },
                    label = { Text(stringResource(tab.label)) },
                )
            }
        },
    ) {
        AppNavHost(navController)
    }
}
```

In `MainActivity` call `AppScaffold()` instead of `AppNavHost()`. Top-level screens lose their back arrow (the
settings screen's `navigationIcon` and its gear button on the list).

## Pitfalls

- Without `saveState`/`restoreState`, every tab switch rebuilds the tab from scratch and loses scroll position.
- Back from any tab returns to the start tab, then leaves the app. That is the platform convention; do not build a
  history of tab switches.
- Each screen keeps its own `Scaffold` and top bar. The navigation suite already pads for the system navigation
  bar; if a screen shows a double gap at the bottom, give its `Scaffold`
  `contentWindowInsets = WindowInsets.safeDrawing.only(WindowInsetsSides.Top + WindowInsetsSides.Horizontal)`.
- Labels must fit at 320 dp with the largest font: keep them to one short word.
- Hiding the bar during a full-screen task (a running timer, a recording): keep the state that decides it in a
  ViewModel scoped to the activity (`viewModel(factory = ...)` called in the host, passed down to the screen), not one
  created inside the screen's back stack entry, or the host and the screen see two different ViewModels.
- Hand-built `NavigationBar` in an outer `Scaffold`: give the outer one
  `contentWindowInsets = WindowInsets.systemBars.only(WindowInsetsSides.Bottom)` and let each screen's own `Scaffold`
  handle the status bar. With the default insets the status bar is counted twice and every title sits too low.

## Check on the emulator

Switch tabs after scrolling a list (scroll is kept), open an item from a tab (bar hides), press back (bar returns),
rotate to landscape and use a tablet profile (rail instead of bar).
