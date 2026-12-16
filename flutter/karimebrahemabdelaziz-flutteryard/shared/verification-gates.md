# Verification Gates

The one non-negotiable rule in FlutterYard:

> **A claim is not a result.** Work is done when a tool says so — not when the agent says so.

Every skill terminates in a gate from this file. A skill with no applicable gate does not ship.

---

## Gate 0 — Static (every Dart change, always)

```bash
dart format <changed files>
dart analyze <changed files>      # or the package, if the change is wide
```

**Pass:** zero errors. Warnings are triaged out loud, never silently ignored.
Mostly automatic — `hooks/dart-format-analyze.sh` runs this on every `Write`/`Edit`.

---

## Gate 1 — Widgetbook (MANDATORY for any widget created or changed)

A widget without a story is unverifiable. No exceptions for "it's just a small widget".

1. **Story exists** and is co-located with the widget:
   - v4 → `<widget>.stories.dart` beside the widget
   - v3 → `@UseCase(name:, type:, designLink:)` builder beside the widget
2. **Scenarios cover the real states** — not just `Default`. At minimum, every state the design
   defines, plus the three that break layouts: longest realistic text, empty/null, loading/error.
3. **Modes cover the project's axes** — light/dark theme, **every locale in `i18n.locales`** (which
   is where RTL comes from: an app that ships Arabic or Hebrew renders RTL or it isn't covered), and
   the viewport breakpoints in the profile.
4. **`designLink` is set** when the widget came from Figma. This is what lets Widgetbook Cloud diff
   the rendered scenario against the design node.
5. **Golden test passes** for every scenario × mode.
6. **Accessibility matchers pass:**
   ```dart
   await expectLater(tester, meetsGuideline(androidTapTargetGuideline));
   await expectLater(tester, meetsGuideline(iOSTapTargetGuideline));
   await expectLater(tester, meetsGuideline(textContrastGuideline));
   await expectLater(tester, meetsGuideline(labeledTapTargetGuideline));
   ```

7. **One widget per file, and no widget-returning helpers.** A `Widget _buildX()` method or getter
   rebuilds with its parent every time and can never be `const`.

**Pass:** `flutter test` green, including goldens and a11y matchers, and:

```bash
dart run ${CLAUDE_PLUGIN_ROOT}/shared/scripts/check_widgets.dart lib
```

**Owner:** `flutteryard:widgetbook`. See it for the v3/v4 API split.

**Enforced by:** `widget-structure.sh` blocks rules 7 on write; `widget-gate.sh` refuses the finish
when 1, 3 or 5 are missing on a widget the task touched. Neither can run on the whole repo — both
are scoped to changed files, so a brownfield project stays usable.

### Golden discipline

`--update-goldens` is a **decision**, never a reflex. When a golden fails, the default assumption is
that the code is wrong. Only after reading the diff and stating why the new rendering is correct may
goldens be regenerated — and the reason goes in the PR description.

---

## Gate 2 — Figma parity (MANDATORY when the widget originated in a design)

1. `get_screenshot` the Figma node.
2. Render the same scenario — Widgetbook Cloud diff if configured, otherwise the local golden PNG.
3. Compare deliberately: spacing scale, corner radii, type ramp, icon sizes, state colors.
4. **Every colour, spacing, radius and text style in the widget resolves through a design token.**
   A literal `Color(0xFF...)`, a bare `EdgeInsets.all(13)`, or an inline `TextStyle(fontSize: 15)` in
   a design-derived widget is a defect — the design system moves and the widget won't.

**Pass:** no unexplained visual delta, zero hardcoded design values.
**Owner:** `flutteryard:figma-to-widget`.

---

## Gate 3 — Maestro on device (MANDATORY for any animation, gesture, transition, or multi-screen flow)

Goldens photograph a single frame. They cannot see a 90 ms overshoot, a dropped frame on entry, a
gesture that doesn't cancel, or a hero that flickers mid-transition. Those are only verifiable on a
running device.

1. `list_devices` → boot a simulator/emulator matching the profile.
2. Run the app (or its `example/`) on that device.
3. `run` a Maestro flow that reaches and triggers the interaction.
4. Capture evidence: `take_screenshot` at the meaningful beats, plus a screen recording of the motion.
5. `inspect_screen` to assert the resulting hierarchy — not just that pixels moved.
6. Compare against the source of truth (the reference video, or the Figma `get_motion_context` curves).
7. **Show the user. Ask for feedback. Iterate.** Motion is a judgement call, and the human owns it.
   Loop until they explicitly approve — never self-certify.

**Pass:** the flow runs green, the recording matches the reference, **and the user says it's done.**
**Owner:** `flutteryard:maestro` (mechanics), `flutteryard:motion-from-video` (the loop).

---

## Gate 4 — Behaviour (any logic change)

```bash
flutter test                       # or the affected package under melos
flutter test --coverage            # when the change is substantial
```

**Pass:** green, and coverage on the changed files did not drop.
**Owner:** `flutteryard:test-strategy`.

---

## Gate 5 — Performance (any change to a scrollable, animation, or build-heavy widget)

```bash
flutter run --profile
```

Then: frame timings from the DevTools timeline, `debugProfileBuildsEnabled` rebuild counts, and a
before/after number.

**Pass:** no new jank frames on the touched surface; rebuild count did not grow.
**Owner:** `flutteryard:perf-audit`.

---

## Reporting a gate

Report the command and its actual output. Never paraphrase a result you did not observe.

```
Gate 1 (Widgetbook)  PASS  flutter test — 18 goldens, 4 a11y matchers, 0 failures
Gate 2 (Figma)       PASS  spacing/radii/type match node 412:88; 0 hardcoded values
Gate 3 (Maestro)     PASS  iPhone 16 Pro / iOS 18.4 — recording attached; user approved on iteration 3
Gate 5 (Perf)        SKIP  no scrollable or animation touched
```

If a gate cannot run — no simulator, no Figma access, no Maestro MCP — say **SKIPPED and why**.
A skipped gate is an honest result. A silently omitted gate is a lie about the state of the code.
