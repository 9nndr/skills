# UI Hierarchy Architecture

The Android Jetpack Compose UI architecture in this library follows a strict 8-tier hierarchy:

$$\text{App} \longrightarrow \text{Route} \longrightarrow \text{Screen} \longrightarrow \text{Pager (Optional)} \longrightarrow \text{Content} \longrightarrow \text{List (Optional)} \longrightarrow \text{Component} \longrightarrow \text{Token}$$

```mermaid
graph TD
    subgraph Level_1["Level 1: App (Root Shell)"]
        App["AppNav / Root Composable<br/>• Single Root Scaffold<br/>• NavHost / Navigation3 Engine<br/>• Global BottomBar & SnackbarHost"]
    end

    subgraph Level_2["Level 2: Route (Stateful Destination)"]
        Route["*Route Composable<br/>• Injects @HiltViewModel<br/>• Collects StateFlow via collectAsStateWithLifecycle()<br/>• Hoists navigation callbacks"]
    end

    subgraph Level_3["Level 3: Screen (Stateless Layout)"]
        Screen["*Screen Composable<br/>• Pure stateless function of immutable UiState<br/>• Handles pull-to-refresh & offline banner<br/>• NO nested Scaffold"]
    end

    subgraph Level_4["Level 4: Pager (Optional - Tabbed Views)"]
        Pager["HorizontalPager / VerticalPager<br/>• PagerState synchronization<br/>• Tab-scoped sub-views & lazy content"]
    end

    subgraph Level_5["Level 5: Content (Section Container)"]
        Content["Screen Content Layout<br/>• Structured screen sub-sections<br/>• Coordinates list, grid, and detail bodies"]
    end

    subgraph Level_6["Level 6: List (Optional - Lazy Containers)"]
        List["LazyColumn / LazyRow / LazyGrid<br/>• Recomposition-scoped with stable keys<br/>• Efficient scrolling container"]
    end

    subgraph Level_7["Level 7: Component (Atoms, Cards, & Molecules)"]
        Component["Cards, Buttons, Avatars, Badges, Media<br/>• Domain-agnostic reusable widgets<br/>• AsyncImage (reserved aspect ratio)<br/>• Lambda event callbacks"]
    end

    subgraph Level_8["Level 8: Token (Foundations)"]
        Tokens["Design System Primitives (:core:design-system)<br/>• ColorScheme (Primary, Surface, Error)<br/>• Typography (TitleMedium, BodyLarge)<br/>• Spacing (8.dp, 16.dp) & Shapes"]
    end

    App --> Route
    Route --> Screen
    Screen --> Pager
    Pager --> Content
    Content --> List
    List --> Component
    Component --> Tokens
```

---

## The 8 Tiers in Detail

### Tier 1: App (`AppNav` / App Composable)
* **Responsibility:** The root container of the application window.
* **Single Scaffold Rule:** Owns the **one and only** `Scaffold` in the application hierarchy. Hosts the shared `SnackbarHost`, top-level `AppBottomBar`, navigation rail, and navigation engine (`NavHost`).
* **Insets & Padding:** Consumes window insets and provides padding to the `NavHost`.
* **Example:** [`AppNavComposableTemplate_Scaffold.md`](../../app-navigation/assets/AppNavComposableTemplate_Scaffold.md).

### Tier 2: Route (`*Route`)
* **Responsibility:** Stateful destination container on the navigation backstack.
* **Stateful Logic:** Injects the `@HiltViewModel`, collects `StateFlow<UiState>` with `collectAsStateWithLifecycle()`, and binds top-level navigation callbacks.
* **Example:** `FooListRoute(onFooItemClick = { ... })`.

### Tier 3: Screen (`*Screen`)
* **Responsibility:** Pure stateless presentation function representing a screen layout.
* **Stateless Purity:** Accepts immutable `UiState` and event lambdas. 100% previewable in Android Studio.
* **Crucial Rule:** **NEVER declare a nested `Scaffold`** inside a Screen.
* **Examples:** [`FooListScreenTemplate.md`](../assets/FooListScreenTemplate.md), [`FooDetailScreenTemplate.md`](../assets/FooDetailScreenTemplate.md).

### Tier 4: Pager (Optional - Tabbed / Swipeable Views)
* **Responsibility:** Tabbed or swipeable sub-views within a screen.
* **Pager Management:** Hosts `HorizontalPager` or `VerticalPager` powered by `rememberPagerState()`.
* **Example:** `FeedCategoryPager(pagerState, categories)`.

### Tier 5: Content (`*Content`)
* **Responsibility:** Structural section wrapper coordinating body content layout.
* **Layout Structuring:** Wraps the screen body, coordinating lists, headers, or empty/error states.
* **Example:** `FooListContent(items = items, onLikeClick = { ... })`.

### Tier 6: List (Optional - Lazy Containers)
* **Responsibility:** Performant scrolling list or grid container.
* **Stable Keys:** Renders items via `LazyColumn` or `LazyRow` with stable keys (`key = { it.id }`) to prevent unnecessary recompositions.
* **Example:** `LazyColumn { items(items, key = { it.id }) { ... } }`.

### Tier 7: Component (Atoms, Cards, & Molecules)
* **Responsibility:** Granular, reusable UI widgets and card containers.
* **Domain Purity:** Components are UI-only and **domain-agnostic**.
* **Examples:**
  * `AsyncImage` with `Modifier.aspectRatio()` (Return Zero DD7 layout-shift-free image).
  * `LikeButton(isLiked: Boolean, count: Int, onClick: () -> Unit)`.
  * `FeedItemCard(item: Item, onClick: () -> Unit)`.

### Tier 8: Token (Foundations)
* **Responsibility:** The atomic visual language of the application defined in `:core:design-system`.
* **Zero Hardcoding Rule:** Always reference tokens from `:core:design-system`:
  * **Color:** `MaterialTheme.colorScheme.*`
  * **Typography:** `MaterialTheme.typography.*`
  * **Spacing:** Centralized spacing tokens (e.g. `Spacing.small = 8.dp`, `Spacing.medium = 16.dp`).
  * **Shape:** `MaterialTheme.shapes.*`.

---

## Architectural Rules & Anti-Patterns

### Rules
1. **Single Root Scaffold:** Only Tier 1 (`AppNav`) may declare a `Scaffold`. Tiers 2–7 must never declare nested `Scaffold`s.
2. **Unidirectional Data Flow:** State flows down (`App -> Route -> Screen -> Pager -> Content -> List -> Component`); events flow up as lambdas (`Component -> List -> Content -> Screen -> Route -> ViewModel`).
3. **Recomposition Isolation:** Leaf components and cards must accept stable, immutable parameters to allow the Compose compiler to skip recomposition when unaffected state changes.

### Anti-Patterns
1. **Nested Scaffolds in Screens:** Wrapping `FeedScreen` or `DetailScreen` in an internal `Scaffold` causes double padding insets, broken snackbars, and clashing bottom navigation bars.
2. **ViewModel Drilling:** Passing `ViewModel` instances down into `Screen`, `Content`, or `Component` tiers. Only the `*Route` composable may interact with the `ViewModel`.
3. **NavController Leaks:** Passing `NavController` into `Screen` or `Component` composables breaks Compose `@Preview`s and ties visual code to navigation routing.
4. **Hardcoded Style Primitives:** Bypassing Design Tokens with ad-hoc colors or padding breaks dynamic theme support (Dark Theme, Dynamic Color) and visual consistency.
