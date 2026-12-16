---
name: golden-tests
description: Write and maintain Flutter golden (visual regression) tests driven off Widgetbook stories, including accessibility matchers and CI determinism. Use when adding golden coverage, when goldens are failing or flaky, when goldens differ between machines and CI, or when deciding whether to regenerate them.
allowed-tools: Bash, Read, Grep, Glob, Edit, Write
---

# golden-tests — the image is the assertion

Goldens are the cheapest real UI verification available: they catch every unintended pixel change
across every state and mode, on every commit. They are also the easiest to render worthless, by
regenerating them whenever they go red.

## When this applies

- Adding visual coverage to a widget.
- Goldens failing, flaky, or disagreeing between local and CI.
- Deciding whether a golden diff is a bug or an intended change.

## The rule

> `--update-goldens` is a **decision**, never a reflex.

When a golden fails, the default assumption is that **the code is wrong**. Only after reading the
diff image and being able to state *why* the new rendering is correct may you regenerate — and the
reason goes in the PR description.

An agent that regenerates goldens to get to green has converted a test suite into a rubber stamp.

## Coverage

Derive it from the Widgetbook stories — one golden per scenario × mode. That's the point of having
the catalogue: the story enumerates the states, the golden pins them.

Minimum per widget: every design state, plus longest-realistic-text, empty, loading/error;
across light/dark, every locale in `i18n.locales` (**RTL included if the app ships it**), each breakpoint, and text scale 2.0.

## Determinism — where flakiness actually comes from

Goldens fail spuriously for a small, fixed set of reasons. Handle all of them up front:

| Cause | Fix |
|---|---|
| Font not loaded → boxes or fallback metrics | Load real fonts in `flutter_test_config.dart`; pre-load `google_fonts` |
| Host platform differs (macOS vs CI Linux) | Pin the CI OS, or generate goldens in a container. Do not maintain two sets |
| Flutter version drift | Goldens are renderer-specific; regenerate deliberately on SDK bumps and say so |
| Animation mid-flight | `await tester.pumpAndSettle()`, or pump to a fixed elapsed time for a pinned mid-state |
| Network images | Always mock. A golden that hits the network is flaky by construction |
| `DateTime.now()` / random data | Inject fixed values. Never let a golden depend on the clock |
| Real device pixel ratio | Set it explicitly in the test harness |

`alchemist` and `golden_toolkit` handle much of this; check `test.golden` in the profile and follow
whatever the project already uses rather than introducing a third approach.

## Accessibility matchers belong in the same test

```dart
await expectLater(tester, meetsGuideline(androidTapTargetGuideline));
await expectLater(tester, meetsGuideline(iOSTapTargetGuideline));
await expectLater(tester, meetsGuideline(textContrastGuideline));
await expectLater(tester, meetsGuideline(labeledTapTargetGuideline));
```

They run in the same `flutter test` pass and cost almost nothing.

**A `textContrastGuideline` failure is a design-token finding.** The colour pair genuinely fails WCAG.
Report it to the user with both colours and the ratio. Do not nudge a colour to make the test green —
that silently forks the app from its design system to hide an accessibility defect.

## Verification gate

```bash
flutter test
flutter test --update-goldens     # only with a stated reason
```

Report:

```
Gate 1  PASS  34 goldens (7 scenarios × 2 themes × ~2 viewports), 4 a11y matchers
              1 regenerated: QuantityStepper/disabled — token surfaceDisabled changed
              in design-system sync 2026-08-14 (intended)
```
