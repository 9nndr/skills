# Screen (UI)
A `Screen` is a stateless Composable that renders immutable `UiState` flows emitted by
ViewModels. User interactions are hoisted as lambda event callbacks. When the
`UiState` updates, Compose only recomposes the child Composables whose parameters have changed
and skips any unaffected UI.


## Component Overview

| Attribute | Specification |
| :--- | :--- |
| **Layer & Scope** | Presentation Layer (`:feature:foo-list`, `:feature:foo-detail`) |
| **Primary API** | `FooListRoute`, `FooListScreen`, `FooDetailRoute`, `FooDetailScreen` |
| **Key Collaborators** | `FooListViewModel`, `FooDetailViewModel`, `:core:ui` Components |

## Public API

| Composable | Parameters | Return Type | Concurrency / Dispatcher | Description |
| :--- | :--- | :--- | :--- | :--- |
| `FooListRoute` | `onFooItemClick: (String) -> Unit, modifier: Modifier = Modifier, vm: FooListViewModel = hiltViewModel()` | `Unit` | `@Composable` (Main) | Stateful route destination; injects `FooListViewModel`, collects `FooListUiState` with lifecycle awareness, and hoists navigation. |
| `FooListScreen` | `uiState: FooListUiState, isRefreshing: Boolean, onRefresh: () -> Unit, onFooItemClick: (String) -> Unit, onLikeClick: (String) -> Unit, onRetry: () -> Unit, modifier: Modifier = Modifier` | `Unit` | `@Composable` (Stateless) | Pure visual function of `FooListUiState`; renders Loading, Error with retry, Empty state, or LazyColumn feed with stable keys. |
| `FooDetailRoute` | `onBackClick: () -> Unit, modifier: Modifier = Modifier, vm: FooDetailViewModel = hiltViewModel()` | `Unit` | `@Composable` (Main) | Stateful detail route destination; injects `FooDetailViewModel`, binds item ID, and hoists back navigation (Pattern 1). |
| `FooDetailScreen` | `uiState: FooDetailUiState, onBackClick: () -> Unit, onLikeClick: (String) -> Unit, onRetry: () -> Unit, modifier: Modifier = Modifier` | `Unit` | `@Composable` (Stateless) | Pure visual function of `FooDetailUiState`; renders full content header, engagement row, and comment list without nested scaffolds (Pattern 1). |
| `FooDetailPattern2Route` | `onBackClick: () -> Unit, modifier: Modifier = Modifier, vm: FooDetailPattern2ViewModel = hiltViewModel()` | `Unit` | `@Composable` (Main) | Stateful detail route destination; injects `FooDetailPattern2ViewModel`, binds item ID, and hoists back navigation (Pattern 2). |
| `FooDetailPattern2Screen` | `uiState: FooDetailPattern2UiState, onBackClick: () -> Unit, onLikeClick: () -> Unit, onRetry: () -> Unit, modifier: Modifier = Modifier` | `Unit` | `@Composable` (Stateless) | Pure visual function of `FooDetailPattern2UiState`; renders heterogeneous insets (Paragraph, Image, Video, Header, Quote) with LazyColumn (Pattern 2). |

## UI Hierarchy: App -> Route -> Screen -> Pager (Optional) -> Content -> List (Optional) -> Component -> Token
Jetpack Compose layouts in this library adhere to a strict 8-tier hierarchy:
1. **App**: Root container (`AppNav`) that owns the single root `Scaffold`, `NavHost`, and bottom navigation.
2. **Route**: Stateful destination (`*Route`) collecting `ViewModel` `UiState` and hoisting navigation callbacks.
3. **Screen**: Pure stateless presentation function (`*Screen`) rendering `UiState`. **Never declares a Scaffold**.
4. **Pager (Optional)**: Tabbed or swipeable sub-views (`HorizontalPager` / `VerticalPager`).
5. **Content**: Section container structuring screen body layout.
6. **List (Optional)**: Performant lazy scrolling container (`LazyColumn` / `LazyRow`) with stable keys.
7. **Component**: Reusable, domain-agnostic UI widgets and cards (buttons, avatars, badges).
8. **Token**: Atomic primitives from `:core:design-system` (colors, typography, spacing, shapes).

For full details and Mermaid diagrams, see [ui_hierarchy.md](ui_hierarchy.md).

## Data Models & Schema

### `FooListUiState` (`UI State`)
*Sealed interface representing the complete Loading-Content-Error (LCE) state machine for the list screen.*

| State Variant / Field | Kotlin Type | Required / Nullable | Default Value | Description |
| :--- | :--- | :--- | :--- | :--- |
| `FooListUiState.Loading` | `data object` | N/A | — | Initial state while cold cache or network head page is hydrating (<100ms). |
| `FooListUiState.Success.items` | `List<FooItem>` | Required | — | Populated list of feed items rendered within `LazyColumn`. |
| `FooListUiState.Success.isOffline` | `Boolean` | Required | `false` | Indicates network disconnection; triggers persistent `OfflineBanner`. |
| `FooListUiState.Error.messageRes` | `@StringRes Int` | Required | — | Localized string resource mapped from `DataError` via `toStringRes()`. |

### `FooDetailUiState` (`UI State`)
*Sealed interface representing the LCE state machine for the detail screen.*

| State Variant / Field | Kotlin Type | Required / Nullable | Default Value | Description |
| :--- | :--- | :--- | :--- | :--- |
| `FooDetailUiState.Loading` | `data object` | N/A | — | State while reading detail cache or fetching authoritative detail entity. |
| `FooDetailUiState.Success.fooItemDetail` | `FooItemDetail` | Required | — | Full presentation model containing base `FooItem` and observed `List<Comment>`. |
| `FooDetailUiState.Success.isOffline` | `Boolean` | Required | `false` | Indicates offline connectivity status. |
| `FooDetailUiState.Error.messageRes` | `@StringRes Int` | Required | — | Localized string resource mapped from `DataError` via `toStringRes()`. |

### `FooDetailPattern2UiState` (`UI State - Pattern 2`)
*Sealed interface representing the LCE state machine for the dedicated detail view with polymorphic insets.*

| State Variant / Field | Kotlin Type | Required / Nullable | Default Value | Description |
| :--- | :--- | :--- | :--- | :--- |
| `FooDetailPattern2UiState.Loading` | `data object` | N/A | — | State while reading cache or fetching full content detail payload. |
| `FooDetailPattern2UiState.Success.detail` | `FooDetail` | Required | — | Authoritative full-content domain entity containing `List<DetailInsetItem>`. |
| `FooDetailPattern2UiState.Error.messageRes` | `@StringRes Int` | Required | — | Localized string resource surfaced in `ErrorState` container with retry button. |

## Rules
### 1. No Nested Scaffolds
Screens must never declare their own `Scaffold`. The root `AppNav` composable owns the application's single `Scaffold` (managing bottom bar, snackbar host, and window insets). Screens take `modifier = Modifier.fillMaxSize()` and render directly within the content padding.

### 2. Route vs Screen Separation (Google Now in Android)
- `*Route`: Stateful composable destination that injects the `@HiltViewModel` and collects `UiState`.
- `*Screen`: Stateless visual composable that accepts immutable `UiState` and event lambdas. 100% previewable in Android Studio.

### 3. Recomposition Scoping with Stable Keys
Lists rendered within screens must provide stable item keys (`key = { it.id }`) to prevent full-list recompositions during insertions or updates.

## Anti-Patterns & Pitfalls

| Anti-Pattern | Why It Fails | Canonical Remediation |
| :--- | :--- | :--- |
| **Nested Scaffolds** | Placing a `Scaffold` inside `FooListScreen` or `FooDetailScreen` introduces duplicate padding, broken window insets, and clashing navigation bars. | Let root `AppNav` own the single `Scaffold`; pass padding into `*Route`. |
| **ViewModel Leaks into Child Components** | Passing `ViewModel` instances into Cards or leaf Components breaks previews and unit tests. | Hoist state to `*Screen`; pass only domain entities or primitive lambdas down. |
| **NavController Leaks into Screens** | Passing `NavController` down to screens couples visual rendering to navigation mechanics. | Expose navigation requests as plain lambda parameters (`onFooItemClick: (String) -> Unit`). |
| **Unstable Keys in Lazy Lists** | Triggers full-list redraws on single-item mutations, violating the <16ms frame render budget. | Always supply `key = { it.id }` within `items()` DSL. |

## Implementation Patterns & Templates
- [FooListScreenTemplate.md](../assets/FooListScreenTemplate.md)
- [FooListScreenStaleWhileRevalidateTemplate.md](../assets/FooListScreenStaleWhileRevalidateTemplate.md)
- [FooDetailScreenTemplate.md](../assets/FooDetailScreenTemplate.md)
- [FooDetailScreenTemplate_Pattern2.md](../assets/FooDetailScreenTemplate_Pattern2.md)
- [FooScreenPreviewsTemplate.md](../assets/FooScreenPreviewsTemplate.md)
- [FooScreenPreviewsStaleWhileRevalidateTemplate.md](../assets/FooScreenPreviewsStaleWhileRevalidateTemplate.md)

## References
- [ui_hierarchy.md](ui_hierarchy.md)
- [snackbar_user_message_pattern.md](../../ui-viewmodel/references/snackbar_user_message_pattern.md)
- [documentation.md](../../app-navigation/references/documentation.md)
- [documentation.md](../../arch-mobile-client-unidirectional-data-flow/references/documentation.md)

## Documentation Web Links
- https://returnzero.dev/study/mobile/concepts/compose
- https://returnzero.dev/study/mobile/concepts/state-management#state-hoisting-in-practice
- https://developer.android.com/develop/ui/compose/libraries#hilt
- https://developer.android.com/training/dependency-injection/hilt-jetpack

## Dependencies
- `androidx.compose.ui:ui`
- `androidx.compose.material3:material3`
- `androidx.lifecycle:lifecycle-runtime-compose`
- `androidx.hilt:hilt-navigation-compose`
- `io.coil-kt:coil-compose`