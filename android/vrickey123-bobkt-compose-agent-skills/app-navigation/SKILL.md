---
name: app-navigation
description: Type-safe Jetpack Compose navigation and Google Navigation 3 architecture (NavDisplay, NavKey, rememberNavBackStack, EntryProviderInstaller), nested graphs, and deep links.
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-09-15'
  keywords:
  - Navigation 3
  - NavDisplay
  - NavKey
  - EntryProviderInstaller
  - Type-Safe Routes
  - Compose Navigation
---

# Presentation: Jetpack Compose & Navigation 3

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| `NavDisplay` | Google Navigation 3 visual display container decoupling backstack state from UI. |
| `NavKey` | Marker interface for type-safe `@Serializable` destination route keys. |
| `rememberNavBackStack` | Observable snapshot state collection (`NavBackStack<NavKey>`) for backstack history. |
| `EntryProviderInstaller` | Hilt multibinding scope (`EntryProviderScope<Any>.() -> Unit`) for decoupled feature routes. |
| `UriDeepLinkMatcher` | Type-safe deep link resolver binding URI templates to typed `NavKey` serializers. |

## Core Rules & Guardrails
1. **Type-Safe NavKey Routes**: Declare routes as `@Serializable data object` or `data class` implementing `NavKey`.
2. **Single Root Scaffold**: Feature screens never declare nested `Scaffold` composables; root `AppNav` manages top/bottom bars.
3. **Decoupled Backstack State**: In Navigation 3, backstacks are observable collections (`add()`, `removeLastOrNull()`).
4. **Hilt Multibinding Isolation**: Features contribute routes via `@IntoSet EntryProviderInstaller` without cross-feature coupling.
5. **SavedStateHandle Extraction**: ViewModels extract parameters via `savedStateHandle.toRoute<T>()` without coupling to NavHost.
6. **Feature UI NavGraph Registration**: Every new feature UI module MUST have a corresponding nested NavGraph entry registered in `AppNavHost` following [`NavHostNestedNavGraphTemplate.md`](assets/NavHostNestedNavGraphTemplate.md).

## Code Templates & Assets
- [AppNavComposableTemplate_Navigation3.md](assets/AppNavComposableTemplate_Navigation3.md): Root NavDisplay container with NavKey backstack.
- [Nav3ModularHiltInstallerTemplate.md](assets/Nav3ModularHiltInstallerTemplate.md): Multibinding navigation installer via Hilt @IntoSet.
- [Nav3DeepLinkTemplate.md](assets/Nav3DeepLinkTemplate.md): UriDeepLinkMatcher and DeepLinkRequest integration.
- [AppNavComposableTemplate_Navigation2.md](assets/AppNavComposableTemplate_Navigation2.md): Legacy Navigation 2 type-safe NavHost.
- [AppNavComposableTemplate_Scaffold.md](assets/AppNavComposableTemplate_Scaffold.md): Single root Scaffold with bottom bar.
- [bottomNavLaunchSingleTopRestoreStateTemplate.md](assets/bottomNavLaunchSingleTopRestoreStateTemplate.md): Multiple backstack tab state restoration.
- [detailDeepLinkTemplate.md](assets/detailDeepLinkTemplate.md): Navigation 2 navDeepLink pattern.
- [DetailViewModelSavedStateTemplate.md](assets/DetailViewModelSavedStateTemplate.md): SavedStateHandle toRoute argument extraction.
- [NavHostNestedNavGraphTemplate.md](assets/NavHostNestedNavGraphTemplate.md): Nested feature graph encapsulation.

## References
- [Navigation Reference Documentation](references/documentation.md)
- [Google Navigation 3 Guide](https://developer.android.com/guide/navigation/navigation-3)
- [Android Developers Type-Safe Navigation Guide](https://developer.android.com/guide/navigation/design/type-safety)

## Trigger Phrases
- "NavDisplay", "rememberNavBackStack", "NavKey"
- "Navigation 3", "EntryProviderInstaller", "modular navigation Hilt"
- "type-safe deep link", "UriDeepLinkMatcher", "single root Scaffold"
