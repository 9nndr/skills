---
name: core-design-system
description: Material 3 design system theme wrapper (AppTheme) managing dark/light ColorSchemes, design tokens, and Compose UI theme verification.
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-12-01'
  keywords:
  - Material 3
  - Design System
  - AppTheme
  - DarkColorScheme
  - LightColorScheme
  - :core:design-system
---

# Presentation: Core Design System

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| `AppTheme` | Root Material 3 theme composable switching between `DarkColorScheme` and `LightColorScheme`. |
| `DarkColorScheme` | `@VisibleForTesting internal` dark palette supplied when `darkTheme = true`. |
| `LightColorScheme` | `@VisibleForTesting internal` light palette supplied when `darkTheme = false`. |
| `AppThemeComposeTest` | Layer 4 instrumented Compose UI test verifying dark/light `MaterialTheme.colorScheme` selection. |

## Core Rules & Guardrails
1. **Isolated Infrastructure Module**: House `AppTheme` and Material 3 design tokens in `:core:design-system` with zero feature module dependencies.
2. **System Theme Defaulting**: Default `darkTheme` to `isSystemInDarkTheme()` while keeping it explicitly configurable for previews and tests.
3. **Test-Visible Color Schemes**: Mark `DarkColorScheme` and `LightColorScheme` `@VisibleForTesting internal` so `AppThemeComposeTest` validates exact instances even when color tokens change.
4. **Instrumented Theme Verification**: Verify `AppTheme` in `src/androidTest/kotlin/` with `createComposeRule()`, `@RunWith(AndroidJUnit4::class)`, and Gradle `testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"`.

## Code Templates & Assets
- [AppThemeTemplate.md](assets/AppThemeTemplate.md): Material 3 `AppTheme` wrapper with `@VisibleForTesting internal` `DarkColorScheme` and `LightColorScheme`.
- [AppThemeComposeTestTemplate.md](../arch-testing-strategies/assets/AppThemeComposeTestTemplate.md): Layer 4 instrumented Compose UI test verifying `AppTheme` dark/light `ColorScheme` selection.

## References
- [Core Design System Reference Documentation](references/documentation.md)
- [Material Design 3 Compose Theming](https://developer.android.com/develop/ui/compose/designsystems/material3)

## Trigger Phrases
- "AppTheme", "DarkColorScheme", "LightColorScheme"
- "design system", "Material 3 theme", ":core:design-system"
