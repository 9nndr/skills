---
name: flutter-theming-design
description: Material 3 theming and design system guidelines for Flutter apps. Covers ColorScheme.fromSeed, modern non-generic palettes, light and dark themes, Riverpod-based theme switching, ThemeExtensions, and consistent UI styling. Use when creating or modifying app themes, colors, typography, component styling, or theme-related UI.
---

# Flutter Theming & Design System

Enforce a consistent, maintainable, modern, and adaptive Material 3 design system across Flutter applications.

## 1. Material 3 Theme Setup

- Always use `useMaterial3: true`.
- Use `ColorScheme.fromSeed()` to generate harmonious color palettes.
- Keep theme configuration centralized in the existing theme structure.
- Reuse the existing `AppTheme` implementation if available.
- Do not create duplicate theme classes or files.

### Theme Configuration

- Define Light and Dark themes when the project supports both.
- Maintain consistent component styling across both themes.
- Use `ThemeData` and `ColorScheme` as the primary styling system.
- Avoid unnecessary custom colors when Material 3 already provides an appropriate color role.

## 2. Color Usage

Never hardcode `Colors.white`, `Colors.black`, or arbitrary colors directly inside widgets for UI styling when theme colors are available.

Use:

```dart
final colorScheme = Theme.of(context).colorScheme;
```

Prefer semantic color roles:
- `primary`
- `onPrimary`
- `secondary`
- `surface`
- `onSurface`
- `surfaceContainer`
- `surfaceContainerLowest`
- `surfaceContainerHighest`
- `error`
- `onError`
- `errorContainer`
- `outline`
- `outlineVariant`

### Rules

- UI colors must adapt to the active theme.
- Avoid duplicating color definitions throughout widgets.
- Do not create additional color abstractions unless necessary.
- Preserve the existing brand color palette unless the user requests a redesign.
- Use opacity carefully (`withValues(alpha: ...)`) and prefer theme-aware colors.

## 3. Light & Dark Themes

Light and Dark themes must maintain:
- Readable text contrast (WCAG AA minimum).
- Consistent brand identity.
- Appropriate surface and background colors.
- Accessible interactive elements.
- Consistent component shapes and borders.

Example:

```dart
ThemeData(
  useMaterial3: true,
  colorScheme: ColorScheme.fromSeed(
    seedColor: seedColor,
    brightness: Brightness.light,
  ),
);
```

For Dark mode, use `Brightness.dark`.

## 4. Theme Switching with Riverpod

When the application requires dynamic theme switching:
- Use the project's existing Riverpod architecture.
- Prefer `NotifierProvider` or `AsyncNotifierProvider` from Riverpod 3.x Stable.
- Store the selected theme mode using the existing persistence mechanism when required.
- Support `ThemeMode.system`, `ThemeMode.light`, and `ThemeMode.dark` when applicable.
- Keep theme state separate from UI widgets.

## 5. ThemeExtension for Custom Semantic Colors

Use `ThemeExtension<T>` only when the application requires semantic colors that are not adequately represented by Material 3 `ColorScheme`.

Examples:
- Success colors
- Warning colors
- Custom brand-specific colors
- Special status indicators

### Requirements

- Support both Light and Dark modes.
- Implement `copyWith`.
- Implement `lerp`.
- Register the extension through `ThemeData.extensions`.
- Access custom colors through `Theme.of(context)`.

## 6. Component Theming

Use centralized component themes when consistent styling is required across the application.

Examples:
- `InputDecorationTheme`
- `ElevatedButtonThemeData`
- `FilledButtonThemeData`
- `OutlinedButtonThemeData`
- `TextButtonThemeData`
- `CardThemeData`
- `AppBarTheme`
- `NavigationBarThemeData`
- `DialogThemeData`
- `BottomSheetThemeData`

## 7. Modern & Non-Generic Theming Craft

When creating a new theme from scratch (without an existing rigid brand guide), avoid dated or generic Material 3 defaults:

- **Intentional Seed Colors**: Never default to generic Material purple (`Colors.deepPurple`) unless requested. Choose a crisp, purposeful brand accent paired with clean neutral surfaces.
- **Clean AppBarTheme**: Set `scrolledUnderElevation: 0`, `surfaceTintColor: Colors.transparent`, and `centerTitle: false` (or match platform conventions) to prevent awkward tinted color shifts on scroll.
- **Modern CardThemeData**: Prefer `elevation: 0`, generous border radius (16–20), `surfaceTintColor: Colors.transparent`, and a subtle 1px `outlineVariant` border over heavy default shadows.
- **Tactile InputDecorationTheme**: Use `filled: true` with a soft `surfaceContainerHighest` / `surfaceContainerLow` fill, 12–14 border radius, and crisp focus borders instead of dated `UnderlineInputBorder`.
- **Consistent Button Shapes**: Configure `FilledButtonThemeData` and `OutlinedButtonThemeData` with comfortable minimum heights (48–52px) and modern rounded corners (12–14).
- **Refined Dark Mode**: Prefer deep tonal surfaces over harsh pure black (`#000000`) backgrounds, keeping surface hierarchy clear via `surfaceContainerLow` / `surfaceContainer` steps.

## 8. Typography

- Use the existing typography system (`Theme.of(context).textTheme`).
- Maintain a clear visual hierarchy: bold, slightly tight-tracked headings (`letterSpacing: -0.3` to `-0.5`) paired with readable body text and muted secondary labels (`onSurfaceVariant`).
- Avoid arbitrary font sizes and font weights throughout widgets.

## 9. Final Requirement

The final implementation must follow the existing project architecture, Material 3 conventions, current Flutter stable APIs, and the user's explicit requirements.

Never write unnecessary code. Only implement what is actually needed.
