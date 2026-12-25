---
name: testing
description: Testing a Flutter app — what to test at each layer, flutter_test widget tests through one pumpApp helper, mocktail mocks in one place, bloc_test for Cubits, http_mock_adapter for network code, overlapping/floating widgets (hit-testing while covered, taps on the right layer, drag bounds), null-field input, regression tests that fail without the fix, common pitfalls, and the pre-release checklist. Use when writing or fixing tests, after finishing a feature or fix, or before a release.
---

# Testing (flutter_test, mocktail, bloc_test, http_mock_adapter)

## Look first

Open `test/helpers/` (mocks, the app-wrapping pump helper, fakes) and one existing test per layer.

## When

After the feature or fix works (unless TDD is asked for). A regression test must **fail on the old
code** — check that before trusting it. UI fixes are confirmed by a person on a real device, not by
running the app yourself.

## What to test where

| Layer | Test | Tools |
|---|---|---|
| DTO / parser / util | input → output; missing or broken input falls back to defaults | `test` |
| Data source | success, server "no" (4xx), unreachable server | `http_mock_adapter` |
| Repository | data → entity, error → `Failure` | `mocktail` |
| Cubit / ViewModel | emitted states, returned values, caching, cleanup | `bloc_test`, `mocktail` |
| Widget / page | what the user sees and can tap, in each language/theme when relevant | `flutter_test` |

## Helpers

- One `mocks.dart` with every `class MockX extends Mock implements X {}`.
- One `pumpApp(widget)` that wraps the widget in the app's theme, localizations and app-wide Cubits
  (with mocked use cases). Add new app-wide Cubits there.
- Fakes for platform plugins (e.g. a fake video player platform).

## Overlapping widgets and null input

- **Overlap:** when one widget can cover another (floating player, popup, expanded menu), assert
  `find.byType(TheCoveredWidget).hitTestable()` is `findsNothing` while something covers it and
  `findsOneWidget` once it's clear. Tap the overlapping widget's own control (e.g. its mute/close
  icon) and assert only its own state changes, not the widget underneath. Drag a movable floating
  widget past every edge and assert it never ends up fully off-screen.
- **Null input:** build the widget/page from an entity with every optional field absent (or a DTO
  missing every optional key) and assert it renders its fallback — not a blank gap, a literal
  `"null"` on screen, or a thrown error — with `tester.takeException()` still null.
- **User-facing vs technical message:** a widget test that feeds a failure with no user-safe
  message asserts the generic localized copy is shown, never the raw exception text or a status
  code; it does not assert on anything sent to crash reporting (that's a unit test on the reporter
  itself, not a widget test).

## Pitfalls

- Off-screen widgets: `skipOffstage: false`.
- Custom `MediaQueryData` needs a real `size`, or `MediaQuery.sizeOf` is zero.
- Looping animations never settle: `pump(duration)` instead of `pumpAndSettle()`.
- `registerFallbackValue(...)` for custom types used with `any()`.
- Packages may store a key in their own field (e.g. showcaseview's `showcaseKey`) — find by that.
- Regenerate DI/l10n code before running tests after changes.

## Before a release

```bash
flutter analyze
flutter test
semgrep scan --config .semgrep/ --metrics=off --error   # if the project uses Semgrep
```

Then on a real phone: every theme and language, a small screen, offline start, a notification tap
from a closed app, and the flavor being released.

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
