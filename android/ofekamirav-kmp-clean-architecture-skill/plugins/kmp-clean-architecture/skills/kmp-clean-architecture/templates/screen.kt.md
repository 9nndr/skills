# Compose Screen Template

**Location (Android-only):** `composeApp/src/androidMain/kotlin/<pkg>/presentation/screens/<feat>/<Feature>Screen.kt`

**Compose Multiplatform:** if shipping CMP for iOS, put under `composeApp/src/commonMain/`.

## Template

```kotlin
@Composable
fun <Feature>Screen(
    modifier: Modifier = Modifier,
    viewModel: <Feature>ViewModel = koinViewModel(),
    onNavigateToDetail: (id: String) -> Unit = {},
) {
    val uiState by viewModel.uiState.collectAsStateWithLifecycle()
    val context = LocalContext.current

    LaunchedEffect(Unit) {
        viewModel.events.collect { msg ->
            Toast.makeText(context, msg, Toast.LENGTH_SHORT).show()
        }
    }

    when (val state = uiState) {
        is <Feature>State.Loading -> LoadingContent(modifier)
        is <Feature>State.Error -> ErrorContent(modifier, state.message, onRetry = {
            viewModel.onEvent(<Feature>Event.Refresh)
        })
        is <Feature>State.Loaded -> <Feature>Content(
            modifier = modifier,
            items = state.items,
            onEvent = viewModel::onEvent,
            onItemClick = onNavigateToDetail,
        )
    }
}

@Composable
private fun <Feature>Content(
    modifier: Modifier,
    items: List<<Entity>>,
    onEvent: (<Feature>Event) -> Unit,
    onItemClick: (String) -> Unit,
) {
    LazyColumn(modifier.fillMaxSize()) {
        items(items, key = { it.id }) { item ->
            <Entity>Row(
                item = item,
                onClick = { onItemClick(item.id) },
                onDelete = { onEvent(<Feature>Event.Delete(item.id)) },
            )
        }
    }
}
```

## SwiftUI (iOS, with SKIE)

```swift
struct <Feature>ScreenView: View {
    @StateObject private var observer = <Feature>Observer()

    var body: some View {
        Group {
            switch observer.state {
            case is <Feature>State.Loading: ProgressView()
            case let s as <Feature>State.Loaded: <Feature>List(items: s.items, vm: observer.vm)
            case let s as <Feature>State.Error: Text(s.message)
            default: EmptyView()
            }
        }
        .task { await observer.start() }
        .onDisappear { observer.vm.clear() }
    }
}

@MainActor
class <Feature>Observer: ObservableObject {
    let vm: <Feature>ViewModel = KoinHelperKt.get<Feature>ViewModel()
    @Published var state: <Feature>State = <Feature>State.Loading()

    func start() async {
        for await s in vm.uiState { state = s as! <Feature>State }
    }
}
```