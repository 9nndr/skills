# Core UI (Shared Component Library)

The `:core:ui` module provides a shared library of domain-agnostic Jetpack Compose components used across feature modules (`:feature:foo-list`, `:feature:foo-detail`, etc.). In the Return Zero multi-module architecture (DD6) and 6-tier UI Hierarchy (Tier 5: Component), cross-cutting UI patterns must not be duplicated within individual feature screens.

---

## Component Overview

| Attribute | Specification |
| :--- | :--- |
| **Layer & Scope** | Shared Presentation (`:core:ui`) |
| **Primary API** | `OfflineBanner`, `EmptyState`, `ErrorState`, `EngagementRow` |
| **Key Collaborators** | `MaterialTheme`, `FooListScreen`, `FooDetailScreen` |

---

## Public API

| Composable | Parameters | Return Type | Concurrency / Dispatcher | Description |
| :--- | :--- | :--- | :--- | :--- |
| `OfflineBanner` | `isOffline: Boolean, modifier: Modifier = Modifier` | `Unit` | `@Composable` (Stateless) | Persistent non-blocking banner indicating network loss (Return Zero DD4). |
| `EmptyState` | `title: String, message: String, actionLabel: String? = null, onActionClick: (() -> Unit)? = null, modifier: Modifier = Modifier` | `Unit` | `@Composable` (Stateless) | Full-screen placeholder rendered when feeds or collections are empty. |
| `ErrorState` | `message: String, onRetry: () -> Unit, modifier: Modifier = Modifier` | `Unit` | `@Composable` (Stateless) | Standardized error message container with an actionable retry button. |
| `EngagementRow` | `liked: Boolean, likeCount: Long, onLikeClick: () -> Unit, modifier: Modifier = Modifier, leadingContent: (@Composable () -> Unit)? = null` | `Unit` | `@Composable` (Stateless) | Action row for like interactions, like counters, and optional leading slot (attribution / avatar). |

---

## Data Models & Schema

### Component Arguments (`Primitive & Slot Schema`)
*All `:core:ui` components are strictly domain-agnostic and parameterize state via primitive types and composable slots.*

| Component | Parameter | Type | Required / Nullable | Default Value | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `OfflineBanner` | `isOffline` | `Boolean` | Required | — | Toggles animated appearance/visibility of the offline indicator. |
| `EmptyState` | `title` | `String` | Required | — | Primary headline for the empty state container. |
| `EmptyState` | `actionLabel` | `String?` | Nullable | `null` | Optional text for call-to-action button. |
| `ErrorState` | `onRetry` | `() -> Unit` | Required | — | Callback invoked when the user taps the retry action button. |
| `EngagementRow` | `likeCount` | `Long` | Required | — | Numeric count formatted and rendered alongside like icon. |

---

## Code Example

```kotlin
@Composable
fun FooListItemCard(
    item: FooItem,
    onLikeClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    Card(modifier = modifier.fillMaxWidth()) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(text = item.title, style = MaterialTheme.typography.titleMedium)
            Spacer(modifier = Modifier.height(8.dp))
            EngagementRow(
                liked = item.actions.liked,
                likeCount = item.counters.likes,
                onLikeClick = onLikeClick
            )
        }
    }
}
```

---

## Architectural Rules & Guardrails

### 1. Domain Agnostic (Zero Feature Model Imports)
Components in `:core:ui` must **never** import domain entities (`FooItem`, `FooDetail`, `Comment`). They only accept primitives (`String`, `Boolean`, `Long`), design tokens, or lambda callbacks. This allows any feature module to consume them without creating circular dependencies.

### 2. Design Token Conformance
Components must strictly adhere to `MaterialTheme` color scheme, typography, and shapes. Raw hex color values (`Color(0xFF...)`) and hardcoded magic dimension values are prohibited.

### 3. No ViewModel or NavController
Leaf components receive state as arguments and emit events as lambdas (`() -> Unit`). They must never inject ViewModels or reference navigation controllers.

---

## Anti-Patterns & Pitfalls

| Anti-Pattern | Why It Fails | Canonical Remediation |
| :--- | :--- | :--- |
| **Importing Domain Entities** | Couples `:core:ui` to specific feature models, preventing reuse and creating circular build dependencies. | Pass primitive values or generic UI-only display models. |
| **Hardcoding Colors or Dimensions** | Breaks Material 3 Light/Dark theme switching and dynamic theming. | Reference `MaterialTheme.colorScheme` and `MaterialTheme.typography`. |
| **Injecting ViewModels into Core Components** | Prevents `@Preview` rendering and isolates components from external state controllers. | Hoist state to screens/routes; pass only state values and event lambdas down. |

---

## Implementation Patterns & Templates
- [OfflineBannerTemplate.md](../assets/OfflineBannerTemplate.md)
- [EmptyStateTemplate.md](../assets/EmptyStateTemplate.md)
- [ErrorStateTemplate.md](../assets/ErrorStateTemplate.md)
- [EngagementRowTemplate.md](../assets/EngagementRowTemplate.md)
- [DataErrorToStringResTemplate.md](../assets/DataErrorToStringResTemplate.md)

---

## References
- [ui_hierarchy.md](../../ui-screen/references/ui_hierarchy.md)
- [documentation.md](../../arch-multi-module-project-structure/references/documentation.md)
- [documentation.md](../../arch-error-handling/references/documentation.md)

---

## Documentation Web Links
- https://returnzero.dev/study/mobile/design/android-app-template#dd6
- https://developer.android.com/develop/ui/compose/designsystems/material3
- https://m3.material.io/

---

## Dependencies
- `androidx.compose.ui:ui`
- `androidx.compose.material3:material3`
- `androidx.compose.foundation:foundation`
