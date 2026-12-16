# Design System Mapping (DESIGN.md to Mobile)

This reference defines how to translate the visual tokens in the workspace's `DESIGN.md` into the mobile theming system (e.g. Jetpack Compose or Compose Multiplatform with Material 3).

---

## 1. Color Mapping (Color Palette)

The colors defined in `DESIGN.md`'s YAML block under `colors:` map to the equivalent `MaterialTheme.colorScheme` properties.

| YAML token in `DESIGN.md` | Compose `ColorScheme` property | Common mobile purpose |
|:---|:---|:---|
| `primary` | `primary` | Main brand color, primary actions, high-emphasis buttons. |
| `on-primary` | `onPrimary` | Content color (text/icons) on primary-colored surfaces. |
| `primary-container` | `primaryContainer` | Medium-emphasis alternative background for primary elements. |
| `on-primary-container` | `onPrimaryContainer` | Text or icons on `primary-container`. |
| `secondary` | `secondary` | High-visibility accents, highlights, key states. |
| `on-secondary` | `onSecondary` | Content on a secondary background. |
| `background` | `background` | Main background of screens or primary views. |
| `on-background` | `onBackground` | Text and icon color on the main background. |
| `surface` | `surface` | Background for cards, dialog containers, bars, and bottom sheets. |
| `on-surface` | `onSurface` | Primary text color on surfaces. |
| `outline-variant` or `surface-border` | `outlineVariant` | Subtle decorative borders of containers and dividers. |
| `error` | `error` | Error states, critical warnings, failed validations. |
| `on-error` | `onError` | Text or icons on the error background. |

### Golden Rule (Theming)
- Never hardcode `Color(0xFF...)` in the presentation screens of the modules.
- Always get colors through the theme: `MaterialTheme.colorScheme.primary` or other relevant properties.
- Ensure **Dark** and **Light** theme support by defining distinct color schemes (`lightColorScheme(...)` and `darkColorScheme(...)`) that match the contrasts defined in `DESIGN.md`.

---

## 2. Typography Mapping

The `typography:` section of `DESIGN.md` determines the font families and hierarchies the mobile app must respect.

### Type Matching
- **Display and Headings**: if `DESIGN.md` specifies distinctive fonts (e.g. *Hanken Grotesk*, *Space Mono*), load them as font resources in the app's design module (usually under `composeResources/font/`) and configure them via `FontFamily`. See the font-resource warning in `SKILL.md` — a missing `.ttf` must not be silently replaced by `FontFamily.Default`.
- **Weights**:
  - `700` or `Bold` -> `FontWeight.Bold`
  - `600` or `SemiBold` -> `FontWeight.SemiBold`
  - `500` or `Medium` -> `FontWeight.Medium`
  - `400` or `Regular` -> `FontWeight.Normal`
- **Line Heights and Letter Spacing**: set them explicitly in the `TextStyle` properties (using `.sp` or `.em` as appropriate) to prevent overlapping text or inconsistent tracking on small screens.

### Compose Configuration Example:
```kotlin
@Composable
fun rememberAppTypography(): Typography {
    val appFontFamily = FontFamily(
        Font(Res.font.hankengrotesk_regular, FontWeight.Normal),
        Font(Res.font.hankengrotesk_medium, FontWeight.Medium),
        Font(Res.font.hankengrotesk_semibold, FontWeight.SemiBold),
        Font(Res.font.hankengrotesk_bold, FontWeight.Bold)
    )
    return remember(appFontFamily) {
        Typography(
            headlineMedium = TextStyle(
                fontFamily = appFontFamily,
                fontWeight = FontWeight.SemiBold,
                fontSize = 24.sp,
                lineHeight = 32.sp
            ),
            bodyMedium = TextStyle(
                fontFamily = appFontFamily,
                fontWeight = FontWeight.Normal,
                fontSize = 14.sp,
                lineHeight = 20.sp
            )
        )
    }
}
```

---

## 3. Shape Mapping

The corner radius of interactive components and containers must reflect the `rounded:` tokens defined in `DESIGN.md`. In Kotlin Multiplatform/Compose this maps via `androidx.compose.material3.Shapes`:

- **Small radii (`rounded.sm`)**: usually for small elements like badges or tooltips. Mapped to `Shapes.small`.
- **Medium radii (`rounded.md` or `rounded.DEFAULT`)**: for text inputs (`OutlinedTextField`), primary buttons, and switches. Mapped to `Shapes.medium`.
- **Large radii (`rounded.lg` or `rounded.xl`)**: for information cards, modal dialogs, and main screen containers. Mapped to `Shapes.large`.

### Compose Example:
```kotlin
val AppShapes = Shapes(
    small = RoundedCornerShape(4.dp),    // corresponds to sm
    medium = RoundedCornerShape(8.dp),   // corresponds to md
    large = RoundedCornerShape(12.dp)    // corresponds to lg
)
```

---

## 4. Mapping Verification

The full workflow (locate, create, or audit `DESIGN.md`) lives in `SKILL.md`. This reference covers only the token → theme translation. Once mapped, verify:

1. **Coverage**: every `DESIGN.md` token has its `ColorScheme` property. A declared but unmapped token is a color someone will end up hardcoding.
2. **Complete pairs**: no `on-*` was left at Material's default value. If `onPrimary` was not defined, text on `primary` comes from the base scheme and breaks the identity.
3. **No literals**: `grep -rn "Color(0x"` over the presentation layer must be empty.
4. **Both themes**: if `DESIGN.md` defines `dark:`, the app is reviewed in dark as well as light. A `darkColorScheme` that is declared and never looked at usually has broken contrasts.
