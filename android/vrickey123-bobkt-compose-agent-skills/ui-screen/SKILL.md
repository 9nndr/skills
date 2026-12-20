---
name: ui-screen
description: Build performant, accessible Jetpack Compose screens (*Route vs *Screen), LazyColumn lists with stable keys, and comprehensive @Preview matrices.
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-09-15'
  keywords:
  - Jetpack Compose
  - Route vs Screen
  - LazyColumn
  - Previews
  - UI Hierarchy
---

# Presentation: Jetpack Compose Screens & Layouts

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| `*Route` Composable | Stateful screen container collecting ViewModel UiState and hoisting navigation. |
| `*Screen` Composable | Pure stateless composable taking immutable `UiState` and event lambdas. |
| `LazyColumn` Keying | Recomposition-stable item identity (`key = { it.id }`) preventing layout jank. |
| 8-Tier UI Hierarchy | Architectural ladder (`App` $\rightarrow$ `Route` $\rightarrow$ `Screen` $\rightarrow$ `Pager (Optional)` $\rightarrow$ `Content` $\rightarrow$ `List (Optional)` $\rightarrow$ `Component` $\rightarrow$ `Token`). |
| Screen Previews | Headless `@Preview` composables rendering Loading, Content, and Error states. |

## Core Rules & Guardrails
1. **Route vs Screen Separation**: `*Route` handles DI and lifecycle state collection; `*Screen` is pure, stateless, and previewable.
2. **LazyColumn Performance**: Always provide stable, unique item keys (`key = { it.id }`) on list items.
3. **Single Root Scaffold**: Never declare nested `Scaffold` inside screens; consume `contentPadding` from root shell.
4. **Consume `:core:ui` Components**: Reuse standard components (`OfflineBanner`, `EmptyState`, `ErrorState`, `EngagementRow`).
5. **Pattern 1 Default**: Use `FooDetailScreenTemplate.md` by default; use `Pattern 2` only when dedicated full-content detail is requested.

## Code Templates & Assets
- [FooListScreenTemplate.md](assets/FooListScreenTemplate.md): Feed/list screen with pull-to-refresh and LazyColumn.
- [FooListScreenStaleWhileRevalidateTemplate.md](assets/FooListScreenStaleWhileRevalidateTemplate.md): Discriminated stale-while-revalidate list screen (`Live`, `Cached`, `Offline`, `Empty`) with state-driven snackbar.
- [FooDetailScreenTemplate.md](assets/FooDetailScreenTemplate.md): Pattern 1 shared-model detail screen.
- [FooDetailScreenTemplate_Pattern2.md](assets/FooDetailScreenTemplate_Pattern2.md): Pattern 2 dedicated full-content detail screen with insets.
- [FooScreenPreviewsTemplate.md](assets/FooScreenPreviewsTemplate.md): Comprehensive @Preview providers across all LCE states.
- [FooScreenPreviewsStaleWhileRevalidateTemplate.md](assets/FooScreenPreviewsStaleWhileRevalidateTemplate.md): @Preview providers for `Live`, `Cached`, `Offline`, and `Empty` states.
- [UI Hierarchy Specification](references/ui_hierarchy.md): Canonical 6-tier mobile layout breakdown.

## References
- [Screen Presentation Documentation](references/documentation.md)
- [Return Zero Deep Dive 01: Compose Architecture](https://returnzero.dev/study/mobile/design/android-app-template#dd1)

## Trigger Phrases
- "FooListScreen", "FooDetailScreen", "Route vs Screen"
- "stateless screen", "LazyColumn keys", "Compose Previews"
- "pull-to-refresh Compose", "UI hierarchy"
