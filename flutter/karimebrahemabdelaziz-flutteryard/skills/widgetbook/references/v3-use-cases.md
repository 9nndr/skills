# Widgetbook v3 — `@UseCase` annotations

Stable line (`widgetbook: ^3.25.0`). This is what most projects run today.

> Verify against the repo before writing. Read an existing use-case and
> `main.directories.g.dart`; this file is a guide, the repo is the truth.

## Packages

```yaml
dependencies:
  widgetbook_annotation: ^3.11.0
dev_dependencies:
  widgetbook_generator: ^3.24.0
  build_runner: any
# in the Widgetbook app package:
dependencies:
  widgetbook: ^3.25.0
```

## The annotation

```dart
import 'package:flutter/material.dart';
import 'package:widgetbook_annotation/widgetbook_annotation.dart' as widgetbook;
import 'package:my_app/features/cart/widgets/quantity_stepper.dart';

@widgetbook.UseCase(
  name: 'Default',
  type: QuantityStepper,
  designLink: 'https://www.figma.com/design/AbC123/App?node-id=412-88',
)
Widget buildQuantityStepperDefault(BuildContext context) {
  return QuantityStepper(
    value: context.knobs.int.slider(label: 'value', initialValue: 1, min: 0, max: 99),
    enabled: context.knobs.boolean(label: 'enabled', initialValue: true),
    onChanged: (_) {},
  );
}
```

| Parameter | Required | Notes |
|---|---|---|
| `name` | yes | Scenario name shown in the tree |
| `type` | yes | The widget's **Type** — drives navigation grouping |
| `path` | no | Custom nav path; `'[Interactions]/buttons'` makes a category |
| `designLink` | no | **Set it for design-derived widgets** — powers Cloud's Figma diff |
| `exclude` | no | Hide from generated output |

One annotated function per scenario. Several per file is normal and preferred — keep them beside
the widget they document.

## Registration

```dart
// in the Widgetbook app's lib/main.dart
import 'main.directories.g.dart';

@widgetbook.App()
class WidgetbookApp extends StatelessWidget {
  const WidgetbookApp({super.key});

  @override
  Widget build(BuildContext context) {
    return Widgetbook.material(
      directories: directories,          // from main.directories.g.dart
      addons: [
        ThemeAddon(themes: [...]),       // or MaterialThemeAddon
        ViewportAddon([...]),
        LocalizationAddon(locales: [...], localizationsDelegates: [...]),
        TextScaleAddon(),
        AlignmentAddon(),
      ],
    );
  }
}
```

```bash
dart run build_runner build --delete-conflicting-outputs
```

## Knobs

`context.knobs.` → `boolean`, `string`, `int.slider`, `int.input`, `double.slider`, `double.input`,
`color`, `duration`, `dateTime`, `object.dropdown`, `object.segmented`, `list.*`. Nullable variants
exist (`stringOrNull`, etc.) — use them to exercise the empty state rather than adding a second
use-case.

Knobs are for **exploration** by a human in the workbench. Goldens should pin values explicitly
rather than depend on knob defaults, so the image is deterministic.

## Addons that matter for Gate 1

| Addon | Why it's part of the gate |
|---|---|
| `ThemeAddon` | Light/dark — half of all colour bugs |
| `ViewportAddon` | Breakpoints; replaces the deprecated `DeviceFrameAddon` |
| `LocalizationAddon` | Locales **and RTL** — must list every `i18n.locales` entry in the profile; the widget gate fails on a missing one |
| `TextScaleAddon` | Accessibility text scaling; finds fixed-height overflow |
| `SemanticsAddon` | Experimental; useful for checking the semantics tree |
| `BuilderAddon` | Wrap use-cases — pair with `accessibility_tools`. The old `AccessibilityAddon` is deprecated |
| `GridAddon` / `InspectorAddon` | Design-review aids, not gates |

## Navigation paths

Default path derives from the component file's location. Override globally, or per use-case via
`path:`. Square brackets create categories: `path: '[Design System]/inputs'`.
