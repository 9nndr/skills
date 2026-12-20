---
name: core-ui
description: Shared Jetpack Compose UI components (OfflineBanner, EmptyState, ErrorState, EngagementRow) adhering to Material 3 tokens.
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-09-15'
  keywords:
  - Material 3
  - OfflineBanner
  - EmptyState
  - ErrorState
  - EngagementRow
---

# Presentation: Shared Core UI Components

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| `OfflineBanner` | Persistent, non-blocking notification bar indicating network disconnection. |
| `EmptyState` | Standardized illustration, message, and action slot for empty list states. |
| `ErrorState` | Reusable error container presenting error message and action retry button. |
| `EngagementRow` | Reusable action row hosting like buttons, comment counts, and optional leading slot. |
| `toStringRes()` | Presentation-layer mapper converting `DataError.Network` / `DataError.Local` to `@StringRes`. |

## Core Rules & Guardrails
1. **Stateless Components**: Core UI composables must be pure functions accepting primitive data and lambdas.
2. **Decoupled from Feature Models**: Never pass feature domain models (`FooItem`) into `:core:ui`.
3. **Material 3 Token Compliance**: Adhere strictly to M3 colors, shapes, and typography tokens.
4. **Theme Parity**: Support dark and light theme rendering with full `@Preview` coverage.

## Code Templates & Assets
- [OfflineBannerTemplate.md](assets/OfflineBannerTemplate.md): Non-blocking persistent offline banner.
- [EmptyStateTemplate.md](assets/EmptyStateTemplate.md): Empty list placeholder with action button slot.
- [ErrorStateTemplate.md](assets/ErrorStateTemplate.md): Standardized error container with retry callback.
- [EngagementRowTemplate.md](assets/EngagementRowTemplate.md): Interactive action bar with like/comment counters.
- [DataErrorToStringResTemplate.md](assets/DataErrorToStringResTemplate.md): `@StringRes` UI mappers for `DataError.Network`, `DataError.Local`, and `RootError`.

## References
- [Core UI Reference Documentation](references/documentation.md)
- [Material Design 3 Compose Guidelines](https://m3.material.io/)

## Trigger Phrases
- "OfflineBanner", "EmptyState", "ErrorState", "EngagementRow"
- "shared UI components", "Material 3 tokens", ":core:ui"
