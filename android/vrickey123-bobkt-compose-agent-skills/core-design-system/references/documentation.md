# Core Design System (`:core:design-system`)

The `:core:design-system` module provides the application's Material 3 theme wrapper (`AppTheme`) and centralized color, typography, and shape design tokens consumed by `:app`, `:core:ui`, and `:feature:*` modules.

---

## Component Overview

| Attribute | Specification |
| :--- | :--- |
| **Layer & Scope** | Core Presentation Infrastructure (`:core:design-system`) |
| **Primary API** | `AppTheme`, `DarkColorScheme`, `LightColorScheme` |
| **Key Collaborators** | `MaterialTheme`, `MainActivity`, `:core:ui`, `:feature:*` screens |

---

## Public API

| Symbol | Visibility / Signature | Description |
| :--- | :--- | :--- |
| `AppTheme` | `@Composable fun AppTheme(darkTheme: Boolean = isSystemInDarkTheme(), content: @Composable () -> Unit)` | Applies either `DarkColorScheme` or `LightColorScheme` to `MaterialTheme`. |
| `DarkColorScheme` | `@VisibleForTesting internal val DarkColorScheme: ColorScheme` | Dark Material 3 color palette exposed as `internal` for exact instance checks in tests. |
| `LightColorScheme` | `@VisibleForTesting internal val LightColorScheme: ColorScheme` | Light Material 3 color palette exposed as `internal` for exact instance checks in tests. |

---

## Architectural Rules & Guardrails

### 1. Centralized Material 3 Tokens
All colors, typography, and shapes belong in `:core:design-system`. Feature screens and `:core:ui` components must read `MaterialTheme.colorScheme` and `MaterialTheme.typography` rather than hardcoding `Color(...)` literals.

### 2. Testable Color Scheme Visibility
Expose `DarkColorScheme` and `LightColorScheme` as `@VisibleForTesting internal val` with a brief comment explaining why. Tests then assert `assertSame(DarkColorScheme, actualColorScheme)` without duplicating palette token values when colors evolve.

### 3. Layer 4 Compose UI Test Configuration
Module `build.gradle.kts` must set `testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"` and include `androidx.compose.ui:ui-test-junit4` (`androidTestImplementation`) and `androidx.compose.ui:ui-test-manifest` (`debugImplementation`).

---

## Anti-Patterns & Pitfalls

| Anti-Pattern | Why It Fails | Canonical Remediation |
| :--- | :--- | :--- |
| **Hardcoding Default Colors in Tests** | Breaks or silently diverges when custom brand colors are added to `Theme.kt`. | Expose `DarkColorScheme` and `LightColorScheme` as `@VisibleForTesting internal` and assert against them directly. |
| **Setting `testInstrumentationRunner` to `AndroidJUnit4`** | Crashes instrumentation startup with `InstantiationException` (no zero-arg constructor). | Use `androidx.test.runner.AndroidJUnitRunner` in Gradle and `@RunWith(AndroidJUnit4::class)` on the test class. |
| **Putting Feature Dependencies in `:core:design-system`** | Introduces circular Gradle dependencies with `:core:ui` and `:feature:*`. | Keep `:core:design-system` strictly domain-agnostic. |

---

## Implementation Patterns & Templates
- [AppThemeTemplate.md](../assets/AppThemeTemplate.md)
- [AppThemeComposeTestTemplate.md](../../arch-testing-strategies/assets/AppThemeComposeTestTemplate.md)

---

## References
- [Core UI Documentation](../../core-ui/references/documentation.md)
- [Multi-Module Project Structure](../../arch-multi-module-project-structure/references/documentation.md)
- [Testing Strategies](../../arch-testing-strategies/references/documentation.md)

---

## Dependencies
- `androidx.annotation:annotation` (`@VisibleForTesting`)
- `androidx.compose.foundation:foundation` (`isSystemInDarkTheme`)
- `androidx.compose.material3:material3` (`MaterialTheme`, `darkColorScheme`, `lightColorScheme`)
- `androidx.compose.ui:ui-test-junit4` (`androidTestImplementation`)
- `androidx.compose.ui:ui-test-manifest` (`debugImplementation`)
