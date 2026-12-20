# Core UI Acceptance Criteria

**Domain**: `core-ui`
**Purpose**: Skill testing acceptance criteria for design system theme tokens, typography, and theme composables.

---

## 1. Correct Import Patterns

### 1.1 Material3 Theme Imports
#### ✅ CORRECT: Theme & Color Tokens
```kotlin
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.ColorScheme
import androidx.compose.material3.Typography
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
```

### 1.2 Anti-Patterns (ERRORS)
#### ❌ INCORRECT: Legacy Material 1 (Material 2) Theme
```kotlin
// WRONG - Mixing Material 2 with Material 3
import androidx.compose.material.MaterialTheme
import androidx.compose.material.Colors
```

---

## 2. Construction & Initialization Patterns

### 2.1 ✅ CORRECT: Theme Composable Wrapper
```kotlin
@Composable
fun AppTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    content: @Composable () -> Unit,
) {
    val colorScheme = if (darkTheme) DarkColorScheme else LightColorScheme
    MaterialTheme(
        colorScheme = colorScheme,
        typography = AppTypography,
        content = content,
    )
}
```

### 2.2 ❌ INCORRECT: Hardcoded Color in Composable
```kotlin
// WRONG - Hardcoded color literal instead of MaterialTheme.colorScheme
val bg = Color(0xFF00FF00)
```

---

## 3. Code Generation & Idiomatic Usage Patterns

### 3.1 ✅ CORRECT: Reading Theme via MaterialTheme Object
```kotlin
color = MaterialTheme.colorScheme.primary
style = MaterialTheme.typography.titleMedium
```

### 3.2 ❌ INCORRECT: Static Global Colors
```kotlin
// WRONG - Static global variable accessing colors directly
color = GlobalColors.primary
```
