# Widgetbook v4 — `*.stories.dart`

> **v4 is prerelease** (`4.0.0-beta.*` as of this writing; `3.25.x` is the stable line).
> The API changes between betas. **Read an existing `*.stories.dart` in the repo and its generated
> output before writing a new one.** Treat everything below as orientation, not as a spec.

v4 is what the Widgetbook "agentic UI engineering" workflow is built on: co-located story files with
a generated, type-safe API that an agent can discover by reading the filesystem.

## Why it suits agents

The generated `_Args` / `_Scenario` types make the widget's real interface machine-readable, so the
agent discovers valid usage instead of guessing it:

```bash
find . -name "*.stories.dart" -not -path "*/build/*"
```

From those files an agent can extract, without running anything:

- which components exist (`Meta(...)` declarations),
- their type-safe argument surface (generated `_Args`),
- known-good configurations (existing `_Scenario`s),
- the legitimate `Mode`s (themes, locales, breakpoints).

**Do this discovery pass before writing a widget.** It is how the agent learns the design system's
actual conventions rather than inventing parallel ones.

## Shape (as of beta.11 — verify in-repo)

```dart
// quantity_stepper.stories.dart — beside quantity_stepper.dart
import 'package:widgetbook/widgetbook.dart';
import 'quantity_stepper.dart';

part 'quantity_stepper.stories.g.dart';

@widgetbook.Meta(component: QuantityStepper)
final $Default = _Story(
  name: 'Default',
  scenarios: [
    _Scenario(
      name: 'long name',
      args: _Args.fixed(
        name: 'Alexandria Featherstonehaugh-Montgomery',
        value: 1,
        enabled: true,
      ),
    ),
    _Scenario(name: 'empty',    args: _Args.fixed(name: '', value: 0)),
    _Scenario(name: 'disabled', args: _Args.fixed(name: 'Item', enabled: false)),
  ],
);
```

Regenerate after every edit:

```bash
dart run build_runner build --delete-conflicting-outputs
```

## Rules that survive API churn

These hold regardless of which beta the project is on:

1. **Co-locate.** `foo.stories.dart` sits beside `foo.dart`. Discovery depends on it.
2. **One scenario per state**, named for the state — `'long name'`, `'empty'`, `'error'` — not `'test2'`.
3. **Modes, not copies.** Theme/locale/breakpoint are Modes applied across scenarios; don't write a
   `DefaultDark` scenario.
4. **Tokens only.** Scenario args and any wrapper styling resolve through
   `.flutteryard/design-system.md` accessors. A literal colour in a story is the same defect as a
   literal colour in the widget.
5. **Wrap interactive elements in `Semantics`** with a label, or `labeledTapTargetGuideline` fails.

## Accessibility, in the same `flutter test` run

```dart
await expectLater(tester, meetsGuideline(androidTapTargetGuideline));
await expectLater(tester, meetsGuideline(textContrastGuideline));
```

These are Flutter-native matchers — they work identically under v3 and v4.

## Migration note

Do not migrate a project from v3 to v4 as a side effect of building a widget. It is a prerelease
dependency bump across the whole catalogue plus a codegen change. Surface it as an option, with the
beta caveat stated plainly, and let the user decide.
