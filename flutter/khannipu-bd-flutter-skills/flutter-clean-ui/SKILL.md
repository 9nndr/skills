---
name: flutter-clean-ui
description: >
  Use this skill when creating, modifying, refactoring, or reviewing Flutter
  screens, widgets, UI layouts, responsive designs, themes, or project folder
  structures. Enforces Feature-First Clean Architecture, reusable widgets,
  consistent design systems, modern UI craft, responsive layouts, and Flutter
  UI best practices.
---

# Flutter UI & Clean Architecture Skill

## Purpose

This skill defines mandatory standards for Flutter UI development,
project organization, widget architecture, modern visual craft,
responsive design, and maintainable code.

Use these rules whenever creating or modifying Flutter UI,
screens, widgets, layouts, themes, or feature structures.

---

## 1. Feature-First Clean Architecture

Organize features inside:

```text
lib/
├── core/
│   ├── constants/
│   ├── errors/
│   ├── network/
│   ├── theme/
│   ├── utils/
│   └── widgets/
│
└── features/
    └── feature_name/
        ├── data/
        │   ├── datasources/
        │   ├── models/
        │   └── repositories/
        │
        ├── domain/
        │   ├── entities/
        │   ├── repositories/
        │   └── usecases/
        │
        └── presentation/
            ├── providers/
            ├── screens/
            └── widgets/
```

### Layer Responsibilities

#### Data Layer
Contains:
- Data sources
- API implementations
- DTOs and models
- JSON serialization
- Repository implementations
- Local data storage

#### Domain Layer
Contains:
- Entities
- Repository contracts
- Use cases
- Business rules

The domain layer must remain independent of Flutter UI and external implementation details.

#### Presentation Layer
Contains:
- Screens
- Widgets
- UI state
- Providers
- Controllers
- UI-specific logic

### Core Directory
Place shared functionality inside `lib/core/`.

Examples:
- Theme and design system
- Colors and typography
- Network clients
- Common utilities
- Constants
- Shared reusable widgets
- Error handling

Do not place feature-specific code inside core.

---

## 2. UI Development Principles

### Widget Composition

- Break large screens into smaller reusable widgets.
- Prefer dedicated widget classes over large build methods.
- Use `StatelessWidget` when state is unnecessary.
- Use `ConsumerWidget` when Riverpod state is required.
- Use `Consumer` only when localized provider access is needed.
- Avoid excessively large widgets.
- Keep widgets focused on a single responsibility.

Do not create long helper methods that return widgets.

Prefer:

```dart
class ProfileHeader extends StatelessWidget {
  const ProfileHeader({
    super.key,
    required this.name,
  });

  final String name;

  @override
  Widget build(BuildContext context) {
    return Text(name);
  }
}
```

Avoid:

```dart
Widget buildProfileHeader() {
  return Column(
    children: [
      // Large widget implementation
    ],
  );
}
```

### Const Constructors

- Use `const` constructors wherever possible.
- Use `const` widgets when their properties are compile-time constants.
- Avoid unnecessary widget recreation.
- Do not force const where dynamic values are required.

### Widget Reusability

- Reuse existing widgets before creating new ones.
- Extract repeated UI patterns into reusable widgets.
- Keep reusable widgets configurable through constructor parameters.
- Avoid creating abstractions for one-time trivial UI.
- Do not duplicate the same UI implementation across screens.

---

## 3. Design System and Theming

Never hardcode design values throughout the UI.

### Colors

Use:

```dart
Theme.of(context).colorScheme
```

Example:

```dart
final colorScheme = Theme.of(context).colorScheme;

Container(
  color: colorScheme.surface,
);
```

Avoid:

```dart
Container(
  color: const Color(0xFF123456),
);
```

Hardcoded colors are allowed only when:
- They are defined in the project's centralized design system.
- They are required for brand identity.
- They represent specific design tokens.

### Text Styles

Use:

```dart
Theme.of(context).textTheme
```

Example:

```dart
Text(
  'Welcome',
  style: Theme.of(context).textTheme.headlineMedium,
);
```

### Spacing

- Follow the existing spacing system.
- Use centralized spacing constants when available.
- Maintain consistent spacing between components.

### Theme

- Respect existing light and dark themes.
- Use `ThemeData` and `ColorScheme` for centralized styling.

---

## 4. Modern & Premium UI Craft (Anti-Generic Rules)

When creating new screens or designing UI without an existing rigid design system, avoid generic, dated Material boilerplate.

### Anti-Generic Standards

- **No default ListTile for rich cards**: Build custom layouts using `Row`, `Column`, `Expanded`, and intentional spacing instead of generic `ListTile` widgets.
- **No heavy default shadows**: Prefer subtle 1px borders (`colorScheme.outlineVariant.withValues(alpha: 0.5)`) or soft, diffused ambient shadows over harsh default `Card` elevations.
- **No default Material purple**: Use cohesive, intentional brand palettes with strong neutral backgrounds (`surface`, `surfaceContainerLowest`) and a single clear accent color.
- **No raw CircularProgressIndicator for full screens**: Use shimmer/skeleton loaders for content loading states, and compact inline spinners only inside buttons.

### Visual Hierarchy & Layout

- **8pt Spacing Grid**: Use consistent spacing multiples (8, 12, 16, 24, 32) with generous whitespace around sections.
- **Modern Surface Radius**: Use generous, consistent border radii (16px–24px for cards/containers, 12px–14px for inputs and buttons, full pill for chips/badges).
- **Clear Typography Contrast**: Pair bold, tight-tracked headings (`letterSpacing: -0.5`) with muted, readable secondary text (`colorScheme.onSurfaceVariant`).
- **Tactile & Clean Inputs**: Prefer filled text fields with subtle borders and clear focus states over dated underlined inputs.
- **Bento & Card Grouping**: Group related metrics or actions into clean, scannable cards with clear visual hierarchy rather than long, flat lists.

---

## 5. Responsive UI

All screens must be responsive.

### Considerations

- Small phones
- Large phones
- Tablets
- Different screen orientations
- Safe areas
- Keyboard visibility
- Dynamic text sizes

### Rules

- Do not assume a fixed screen size.
- Avoid unnecessary fixed widths and heights.
- Prefer flexible layouts.
- Use `Expanded` and `Flexible` appropriately.
- Use `LayoutBuilder` when layout decisions depend on available space.
- Use `MediaQuery` only when necessary.
- Prevent overflow errors.

### Responsive Layout Widgets

- `Flexible`
- `Expanded`
- `Wrap`
- `LayoutBuilder`
- `SingleChildScrollView`
- `ListView`
- `GridView`
- `SafeArea`

---

## 6. Flutter Widget Best Practices

### Deprecated Widgets

Do not use deprecated widgets or APIs. Use `PopScope` instead of `WillPopScope`.

### Forms

- Use `Form` and `TextFormField` where appropriate.
- Provide clear validation messages.
- Use proper keyboard types (`keyboardType`).
- Set appropriate text input actions (`textInputAction`).
- Prevent content from being obscured by the keyboard.

### Buttons

- Use existing button components and theme (`FilledButton`, `OutlinedButton`, `TextButton`).
- Provide clear loading and disabled states.
- Prevent duplicate submissions.

### Lists

- Use `ListView.builder` for large or dynamic lists.
- Use `GridView.builder` for dynamic grids.
- Provide stable keys where appropriate (`ValueKey`).

---

## 7. UI State and Riverpod

When the project uses Riverpod:

- Follow the `flutter-riverpod-rules` skill.
- Use `ConsumerWidget` for provider-dependent screens.
- Use `ref.watch` for reactive state.
- Use `ref.read` for callbacks and actions.
- Keep business logic outside UI widgets.
- Handle loading, success, and error states explicitly.

---

## 8. Accessibility

Build accessible interfaces:

- Use readable font sizes.
- Maintain sufficient color contrast (WCAG AA).
- Do not communicate status through color alone.
- Use `Semantics` labels where appropriate.
- Make touch targets sufficiently large (48x48 dp minimum).
- Support screen readers.
- Respect system text scaling.

---

## 9. Loading, Empty, and Error States

Every data-driven screen must handle:
- Loading state
- Success state
- Empty state
- Error state

Do not leave screens blank during async operations.

---

## 10. Code Quality & Workflow

- Follow Dart formatting conventions.
- Use meaningful class and variable names.
- Avoid deeply nested widgets when composition can improve readability.
- Modify only files relevant to the requested task.
- Preserve existing functionality unless explicitly instructed otherwise.
