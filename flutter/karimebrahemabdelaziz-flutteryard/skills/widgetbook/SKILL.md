---
name: widgetbook
description: Author and verify Widgetbook stories/use-cases for Flutter widgets — the mandatory Gate 1 surface. Use when creating or changing any widget, when a widget needs a use-case or story, when setting up Widgetbook in a project, when wiring designLink to Figma, or when running golden and accessibility checks over the catalogue. Handles both Widgetbook v3 (@UseCase) and v4 (*.stories.dart).
allowed-tools: Bash, Read, Grep, Glob, Write, Edit
---

# widgetbook — the catalogue is the verification surface

A widget you can only see by navigating the app three screens deep is a widget nobody checks.
Widgetbook renders every state in isolation, across every theme/locale/viewport, which is what makes
goldens, accessibility matchers, and Figma diffing possible at all.

**Gate 1 is not optional.** Every public widget gets a story before it is done.

## When this applies

- Any widget created or changed (the `require-story-for-widget` hook will nudge you).
- Setting up Widgetbook, or wiring `designLink` / Widgetbook Cloud.
- Being asked which states or modes a widget should cover.

## First: which version?

Read `widgetbook.version` from `.flutteryard/profile.md`. **The two APIs are unrelated** — writing v4
syntax into a v3 project produces code that doesn't compile.

| | v3 (stable, `3.25.x`) | v4 (prerelease, `4.0.0-beta.*`) |
|---|---|---|
| Unit | `@UseCase` annotated builder function | `<widget>.stories.dart` with `Meta` + scenarios |
| Registration | `@App()` → `main.directories.g.dart` | generated per-story API |
| Detail | `references/v3-use-cases.md` | `references/v4-stories.md` |

**Confirm against the project, not against memory.** Both references say the same thing: read an
existing story in this repo and the generated output beside it before writing a new one. v4 is beta
and its API moves between betas.

```bash
find . -name "*.stories.dart" -not -path "*/build/*" | head        # v4
grep -rl "@widgetbook.UseCase\|@UseCase(" --include=*.dart . | head # v3
```

If the project has neither, ask before installing — adopting Widgetbook is a real decision with a
codegen and CI cost, not a side effect of building one widget.

## What a story must cover

A story with one `Default` scenario passes the hook and verifies nothing. Coverage means:

**States** — every state the design defines, plus the three that break real layouts:
1. **Longest realistic content.** Not `'Test'`. A 40-character name, a 3-line description, `1,234,567 SAR`.
2. **Empty / null / zero.** No avatar, no items, no subtitle.
3. **Loading and error**, if the widget has them.

Plus: disabled, selected, focused, pressed — whatever the component actually supports.

**Modes** — the axes in the profile:
- Light **and** dark theme.
- Every supported locale. **If `i18n.locales` includes Arabic or Hebrew, RTL is mandatory** — mirrored
  padding, icon direction, and text alignment break silently and constantly. Use
  `EdgeInsetsDirectional` and `start`/`end`, never `left`/`right`, and prove it with an RTL scenario.
- The viewport breakpoints the app supports.
- Text scale at ~2.0 — where fixed-height rows overflow.

**`designLink`** — set it whenever the widget came from a design. It is what lets Widgetbook Cloud
diff the rendered scenario against the Figma node, and what `figma-to-widget` uses to re-verify later.

## Process

1. Read a neighbouring story in this repo. Match its structure, naming, and knob style exactly —
   consistency across the catalogue matters more than any convention this skill could impose.
2. Read the widget's constructor. One knob per meaningful parameter; sensible realistic defaults.
3. Write the story co-located with the widget (`lib/.../foo.dart` → `foo.stories.dart` or the
   project's use-case convention).
4. Regenerate if the project uses codegen:
   ```bash
   dart run build_runner build --delete-conflicting-outputs
   ```
5. Add the golden + accessibility test (see `flutteryard:golden-tests`).
6. Run Gate 1.

## Verification gate

```bash
flutter test                       # goldens + a11y matchers for the affected stories
```

Accessibility matchers are part of the gate, not an extra:

```dart
await expectLater(tester, meetsGuideline(androidTapTargetGuideline));
await expectLater(tester, meetsGuideline(iOSTapTargetGuideline));
await expectLater(tester, meetsGuideline(textContrastGuideline));
await expectLater(tester, meetsGuideline(labeledTapTargetGuideline));
```

`textContrastGuideline` failing is a **design-token** finding, not a test problem — the pair of
colours genuinely fails WCAG. Report it to the user; do not swap in a nearby colour to make it green.

Then, if Widgetbook Cloud is configured:

```bash
dart run widgetbook_cli cloud build push --api-key <key>   # usually CI's job, not yours
```

Cloud is the **human** review surface — visual diffs per scenario across modes, and reviewer
sign-off. Pushing a build is not a pass; a reviewer approving it is.

## Anti-patterns

- One `Default` scenario and calling the widget covered.
- `'Lorem ipsum'` everywhere — it hides every real overflow bug. Use content the app will actually show.
- Stories that construct fake data inline in ten different shapes. Share fixtures.
- Rebuilding goldens to make a red test green without reading the diff first.
- Adding Widgetbook to a project without asking.
