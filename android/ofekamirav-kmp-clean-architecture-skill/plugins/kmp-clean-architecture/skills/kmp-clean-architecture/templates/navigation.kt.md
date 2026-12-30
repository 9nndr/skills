# Cross-Platform Navigation Template

**Which navigation model?**

| UI strategy | Choose |
| --- | --- |
| Shared Compose Multiplatform UI (Q5 option 1) | **Navigation 3** — see the Nav3 section below |
| Compose on Android + SwiftUI on iOS (Q5 option 2) | Sealed `Screen` routes + state-driven SwiftUI switch (sections below). Nav3 is Compose-only — it cannot drive a SwiftUI screen. |

---

## Compose + SwiftUI split (Q5 option 2) — primary path

Android navigates with **routes** (Navigation-Compose NavHost); iOS navigates by **state** (SwiftUI switching on the shell VM's resolved destination). Both gate on the same `MainViewModel` StateFlows and consume the same `AppNavigationEvent` one-shots. Concepts: `reference/navigation-and-shell.md`; shell VM: `templates/main-viewmodel.kt.md`.

## Android — Screen.kt (route table)

**`composeApp/src/androidMain/kotlin/<pkg>/presentation/navigation/Screen.kt`**
```kotlin
sealed class Screen(
    val route: String,
    val title: String = "",
    val showInBottomBar: Boolean = false,
) {
    // Auth
    object Login : Screen("login_screen")
    object Register : Screen("register_screen")
    object CompleteRegister : Screen("complete_register_screen")

    // Tabs
    object Home : Screen("home_screen", "<AppName>", true)
    object Items : Screen("items_screen", "Items", true)
    object Profile : Screen("profile_screen", "Profile", true)

    // Arg routes: pattern route + createRoute() builder
    object ItemDetails : Screen("item_details_screen/{itemId}", "Details") {
        fun createRoute(itemId: String) = "item_details_screen/$itemId"
    }
    object Chat : Screen("chat_screen/{chatId}?counterpartyName={counterpartyName}") {
        fun createRoute(chatId: String, counterpartyName: String? = null): String {
            var route = "chat_screen/$chatId"
            if (!counterpartyName.isNullOrBlank()) route += "?counterpartyName=${Uri.encode(counterpartyName)}"
            return route
        }
    }
}
```

## Android — AppNavigation.kt (NavHost gated on shell VM)

**`composeApp/src/androidMain/kotlin/<pkg>/presentation/navigation/AppNavigation.kt`**
```kotlin
@Composable
fun AppNavigation(mainViewModel: MainViewModel = koinInject()) {   // shell VM is a Koin single
    val navController = rememberNavController()
    val uid by mainViewModel.uidState.collectAsState()
    val isInitialCheckDone by mainViewModel.isInitialCheckDone.collectAsState()
    val isAppReady by mainViewModel.isAppReady.collectAsState()
    val isProfileIncomplete by mainViewModel.isProfileIncomplete.collectAsState()
    val navigationEvent by mainViewModel.navigationEvent.collectAsState(initial = null)

    // Derive one destination from the shell state; null = still bootstrapping.
    val appUiState by remember(uid, isProfileIncomplete, isInitialCheckDone, isAppReady) {
        derivedStateOf {
            val stillLoading = !isInitialCheckDone || !isAppReady
            val destination = when {
                stillLoading -> null
                uid == null -> AppDestination.Login
                isProfileIncomplete -> AppDestination.CompleteRegister
                else -> AppDestination.Home
            }
            AppUiState(isLoading = stillLoading, destination = destination)
        }
    }

    // Pin startDestination to the FIRST resolved destination; never mount
    // NavHost while destination == null or Login flashes for one frame.
    val startDestination = remember(appUiState.destination != null) {
        appUiState.destination?.toRoute() ?: Screen.Login.route
    }

    // React to later destination changes (logout, profile completed).
    LaunchedEffect(appUiState) {
        val dest = appUiState.destination ?: return@LaunchedEffect
        navController.navigateSafe(dest.toRoute()) { popUpTo(0) { inclusive = true } }
    }

    // Deep-link consumption: navigate, then consume so it never replays.
    LaunchedEffect(navigationEvent) {
        navigationEvent?.let { event ->
            when (event) {
                AppNavigationEvent.NavigateToHome ->
                    navController.navigateSafe(Screen.Home.route)
                is AppNavigationEvent.NavigateToDetails ->
                    navController.navigateSafe(Screen.ItemDetails.createRoute(event.itemId))
                is AppNavigationEvent.NavigateToChat ->
                    navController.navigateSafe(
                        Screen.Chat.createRoute(event.conversationId, event.counterpartyName)
                    ) { popUpTo(Screen.Home.route); launchSingleTop = true }
                is AppNavigationEvent.NavigateToRequests ->
                    navController.navigateSafe("${Screen.Items.route}?tab=${event.subTabIndex}")
            }
            mainViewModel.consumeNavigationEvent()
        }
    }

    Scaffold(/* bottomBar shown when currentRoute matches showInBottomBar screens */) {
        if (appUiState.destination != null) {
            NavHost(navController, startDestination = startDestination) {
                composable(Screen.Login.route) { LoginScreen(/* ... */) }
                composable(Screen.Home.route) { HomeScreen(/* ... */) }
                composable(Screen.ItemDetails.route) { back ->
                    ItemDetailsScreen(itemId = back.arguments?.getString("itemId").orEmpty())
                }
            }
        } else {
            BrandedLoadingScreen()   // splash / bootstrap
        }
    }
}
```

Call `mainViewModel.onAppForeground()` from `MainActivity.onStart()`.

## iOS — MainViewModelWrapper.swift (SKIE AsyncSequence bridge)

**`iosApp/iosApp/Screens/Main/MainViewModelWrapper.swift`**
```swift
@MainActor
final class MainViewModelWrapper: ObservableObject {
    let viewModel: MainViewModel                    // Koin single via KoinKt.mainViewModel()

    @Published var uid: String? = nil
    @Published var isInitialCheckDone = false
    @Published var isAppReady = false
    @Published var isProfileIncomplete = false
    @Published var navigationEvent: AppNavigationEvent? = nil

    private var tasks: [Task<Void, Never>] = []

    /// State-driven routing target. nil = show loading overlay.
    var resolvedDestination: AppDestination? {
        if !isInitialCheckDone || !isAppReady { return nil }
        if uid == nil { return AppDestination.Login() }
        if isProfileIncomplete { return AppDestination.CompleteRegister() }
        return AppDestination.Home()
    }

    init() {
        self.viewModel = KoinKt.mainViewModel()
        // SKIE exposes StateFlow as AsyncSequence — one Task per flow.
        tasks.append(Task { for await value in viewModel.uidState { self.uid = value } })
        tasks.append(Task { for await value in viewModel.isInitialCheckDone {
            self.isInitialCheckDone = value?.boolValue ?? false } })
        tasks.append(Task { for await value in viewModel.isAppReady {
            self.isAppReady = value?.boolValue ?? false } })
        tasks.append(Task { for await value in viewModel.isProfileIncomplete {
            self.isProfileIncomplete = value?.boolValue ?? false } })
        tasks.append(Task { for await event in viewModel.navigationEvent {
            guard let event else { continue }       // nil = consumed marker, ignore
            self.navigationEvent = event } })
    }

    deinit { tasks.forEach { $0.cancel() } }
    // MainViewModel is a Koin single — never call clear() on it.

    func willEnterForeground() { viewModel.onAppForeground() }
    func didEnterBackground() { viewModel.stopSyncs() }
    func clearNavigationEvent() {
        navigationEvent = nil
        viewModel.consumeNavigationEvent()
    }
}
```

## iOS — AppNavigationView.swift (state-driven switch)

**`iosApp/iosApp/Navigation/AppNavigationView.swift`**
```swift
struct AppNavigationView: View {
    @EnvironmentObject var mainViewModel: MainViewModelWrapper
    @State private var path = NavigationPath()
    @State private var selectedTab: AppRoute = .home

    // App-scoped tab VMs: created lazily once uid exists + destination == .home,
    // reset to nil on SUSTAINED logout (uid == nil AND isInitialCheckDone) so
    // transient nil flickers during foreground revalidation don't thrash them.
    @State private var homeViewModel: HomeViewModelWrapper? = nil

    var body: some View {
        ZStack {
            NavigationStack(path: $path) { mainContentView }
            if mainViewModel.resolvedDestination == nil { LoadingOverlay() }
        }
        .onReceive(mainViewModel.$navigationEvent) { event in
            if let event {
                handleNavigationEvent(event)
                mainViewModel.clearNavigationEvent()      // consume exactly once
            }
        }
        .onChange(of: mainViewModel.resolvedDestination) { _ in ensureTabVMsIfNeeded() }
    }

    @ViewBuilder private var mainContentView: some View {
        if let destination = mainViewModel.resolvedDestination {
            switch onEnum(of: destination) {              // SKIE sealed-class switch
            case .login: LoginFlowView()
            case .completeRegister: CompleteRegisterScreen(
                onDone: { mainViewModel.viewModel.signalProfileComplete() })
            case .home: tabBarView                        // uses lazily-built tab VMs
            }
        }
    }

    private func handleNavigationEvent(_ event: AppNavigationEvent) {
        switch onEnum(of: event) {
        case .navigateToHome: selectedTab = .home
        case .navigateToDetails(let e): path.append(AppRoute.details(id: e.itemId))
        case .navigateToRequests(let e): selectedTab = .items /* + sub-tab from e.subTabIndex */
        case .navigateToChat(let e): path.append(AppRoute.chat(id: e.conversationId))
        }
    }

    private func ensureTabVMsIfNeeded() {
        let isLoggedOut = mainViewModel.uid == nil && mainViewModel.isInitialCheckDone
        if isLoggedOut { homeViewModel = nil; return }    // no data leak between users
        guard mainViewModel.resolvedDestination is AppDestination.Home else { return }
        if homeViewModel == nil { homeViewModel = HomeViewModelWrapper() }
    }
}
```

## iOS — iOSApp.swift (scenePhase → foreground hook)

```swift
@main
struct iOSApp: App {
    @StateObject private var mainVM = MainViewModelWrapper()
    @Environment(\.scenePhase) private var scenePhase
    @State private var didInitialLoad = false

    init() { KoinKt.doInitKoin(config: nil) }

    var body: some Scene {
        WindowGroup {
            AppNavigationView().environmentObject(mainVM)
                .onChange(of: scenePhase) { phase in
                    switch phase {
                    case .active:
                        if !didInitialLoad { mainVM.startSyncs(initialLoad: true); didInitialLoad = true }
                        else { mainVM.willEnterForeground() }   // → onAppForeground()
                    case .inactive, .background: mainVM.didEnterBackground()
                    @unknown default: break
                    }
                }
        }
    }
}
```

## Navigation 3 — Compose Multiplatform shared UI (Q5 option 1, modern)

For shared Compose UI, use Navigation 3: the **backstack is plain state you own** (`NavBackStack`, or your own `SnapshotStateList` of keys), rendered by `NavDisplay` + `entryProvider`. Keys are **serializable `NavKey` objects**, not route strings — no string parsing, args are typed fields. Deep links = `MainViewModel.navigationEvent` mutating the backstack directly.

```kotlin
// Verified <YYYY-MM-DD> — Nav3 multiplatform artifacts are still evolving; verify
// exact artifact names + versions against reference/tech-stack.md sources.
// org.jetbrains.androidx.navigation3:* (CMP) / androidx.navigation3:* : <<VERIFY_LATEST>>

@Serializable data object Home : NavKey
@Serializable data object Login : NavKey
@Serializable data class ItemDetails(val itemId: String) : NavKey
@Serializable data class Chat(val chatId: String, val counterpartyName: String? = null) : NavKey

@Composable
fun AppNav(mainViewModel: MainViewModel = koinInject()) {
    val backStack = rememberNavBackStack(Home)          // state, not a controller
    val navigationEvent by mainViewModel.navigationEvent.collectAsState(initial = null)

    // Auth gating: replace the whole stack when the resolved destination changes
    // (same shell-VM inputs as the split path: uid / isAppReady / isProfileIncomplete).

    // Deep links: manipulate the backstack directly, then consume.
    LaunchedEffect(navigationEvent) {
        navigationEvent?.let { event ->
            when (event) {
                AppNavigationEvent.NavigateToHome -> { backStack.clear(); backStack.add(Home) }
                is AppNavigationEvent.NavigateToDetails -> backStack.add(ItemDetails(event.itemId))
                is AppNavigationEvent.NavigateToChat ->
                    backStack.add(Chat(event.conversationId, event.counterpartyName))
                else -> {}
            }
            mainViewModel.consumeNavigationEvent()
        }
    }

    NavDisplay(
        backStack = backStack,
        onBack = { backStack.removeLastOrNull() },
        entryDecorators = listOf(
            rememberSaveableStateHolderNavEntryDecorator(),
            rememberViewModelStoreNavEntryDecorator(),   // per-entry VM scope — pairs with
        ),                                               // lifecycle-viewmodel (viewmodel.kt.md Option A)
        entryProvider = entryProvider {
            entry<Login> { LoginScreen(/* ... */) }
            entry<Home> { HomeScreen(/* ... */) }
            entry<ItemDetails> { key -> ItemDetailsScreen(itemId = key.itemId) }
            entry<Chat> { key -> ChatScreen(chatId = key.chatId) }
        },
    )
}
```

Nav3 notes:
- Requires viewmodel.kt.md **Option A** (androidx `ViewModel` in commonMain) for `rememberViewModelStoreNavEntryDecorator()` to scope a VM per backstack entry.
- Because the backstack is a `SnapshotStateList`, "popUpTo(0)" is just `backStack.clear()` — the shell VM's destination logic stays identical to the split path.
- Nav3 is **Compose-only**: if iOS is SwiftUI, use the split path above instead.

## Notes

- **Same brain, two bodies.** All routing decisions live in `MainViewModel`; Android translates them to NavController routes, iOS to a `switch` over `resolvedDestination`. Never duplicate auth logic in either UI layer.
- **Pin Android's `startDestination`** to the first resolved destination and don't mount NavHost before bootstrap resolves — otherwise Login renders for one frame under the splash.
- **Deep-link protocol on both platforms:** collect `navigationEvent` → navigate → `consumeNavigationEvent()`. The `null` marker emitted by consume must be ignored by collectors.
- **iOS tab VMs are `@State`, keyed on uid + `isInitialCheckDone`.** Only a sustained logout clears them; transient `resolvedDestination == nil` flickers (foreground revalidation) must keep existing VMs.
- Use a `navigateSafe` extension on Android that no-ops when the destination route doesn't exist or is the current route — protects against double-taps and events firing mid-transition.
- `onEnum(of:)` is SKIE's exhaustive-switch bridge for Kotlin sealed classes; without SKIE you'd chain `if let ... as?` casts.
