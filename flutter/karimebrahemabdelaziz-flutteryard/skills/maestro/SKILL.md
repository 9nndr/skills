---
name: maestro
description: Drive and verify a Flutter app on a real simulator/emulator via the Maestro MCP server — the mandatory Gate 3 surface for animations, gestures, transitions, and multi-screen flows. Use when verifying an interaction actually works on device, recording motion for review, authoring .maestro flows, or when a golden test cannot prove what a moving UI does.
allowed-tools: Bash, Read, Grep, Glob, Write, Edit
---

# maestro — verify on a device, because goldens only see one frame

A golden proves a widget renders. It cannot see a 90 ms overshoot, a dropped frame on entry, a
gesture that fails to cancel, or a hero that flickers mid-transition. Those are only observable on a
running device — which is what Maestro gives you, through the MCP server, without leaving the session.

**Gate 3 is mandatory for anything that moves.**

## When this applies

- Any animation, transition, gesture, or interaction was built or changed.
- A user flow spans more than one screen.
- A bug is described in motion terms ("it jumps", "it flickers", "the sheet snaps back").
- `flutteryard:motion-from-video` needs a device loop.

**Not** for pure static widgets — that's Gate 1 (`flutteryard:widgetbook`). Don't boot a simulator to
check a padding value.

## Setup

```bash
maestro --version                     # CLI must be installed
claude mcp add maestro -- maestro mcp # register the MCP server
```

If the MCP server is unreachable, **say so and report Gate 3 as SKIPPED**. Do not substitute a
golden test and call the motion verified — they do not test the same thing.

## The tools

| Tool | Use it for |
|---|---|
| `list_devices` | Enumerate simulators/emulators. Pick one matching the profile; state which. |
| `open_maestro_viewer` | Embed the device in the session — do this first for anything interactive |
| `inspect_screen` | View hierarchy as JSON. **Read this before targeting an element**, never guess a selector |
| `take_screenshot` | A frame, for visual comparison or to disambiguate |
| `run` | Execute a flow — inline YAML, a file, or a directory |
| `cheat_sheet` | Command syntax reference — consult it rather than recalling syntax |
| `run_on_cloud` / `get_cloud_run_status` / `list_cloud_devices` | Cross-device matrix runs |

## Flutter-specific: Maestro sees the accessibility tree

Maestro is black-box — it drives the device through the same tree a screen reader uses. For Flutter
this has one large consequence:

> **A widget with no semantics is invisible to Maestro.** `Key` and `ValueKey` are Flutter-internal
> and do **not** appear in the accessibility tree.

Make elements addressable deliberately:

```dart
Semantics(
  identifier: 'checkout_submit_button',   // -> resource-id (Android) / accessibilityIdentifier (iOS)
  label: 'Place order',                   // -> what a screen reader announces
  button: true,
  child: ...,
)
```

Then target the stable identifier, not display text:

```yaml
- tapOn:
    id: "checkout_submit_button"
```

This is a genuine two-for-one: the same `Semantics` that makes the flow addressable is what makes
`labeledTapTargetGuideline` pass in Gate 1. If a widget is hard to target in Maestro, that is usually
an accessibility defect, not a testing inconvenience — fix the widget, don't reach for coordinates.

## Run mode matters for motion

```bash
flutter run --profile -d <device-id>
```

**Verify motion in profile mode, not debug.** Debug builds run unoptimised with assertions on; they
drop frames the user will never see and hide jank the user will. Judging an animation in debug mode
produces false findings in both directions.

Shader jank on first run is also real and specific to release/profile — if a transition stutters only
the first time, that's a shader compilation issue, not your curve.

## Process

1. **Read the profile** — `maestro.example_app`, `maestro.present`.
2. `list_devices` → boot/select a device. Name it in the report.
3. Launch the app in **profile** mode on that device.
4. `open_maestro_viewer` so the user can watch.
5. `inspect_screen` → learn the actual hierarchy and pick real selectors.
6. Author the flow (see `references/flows.md`). Start inline via `run`, iterate, then save it under
   `.maestro/` once it's green — a verified flow is a regression test you get for free.
7. Capture evidence: `startRecording` / `stopRecording` around the motion, `takeScreenshot` at the
   meaningful beats.
8. Assert the **outcome**, not just that pixels moved: `assertVisible` on the destination state,
   `inspect_screen` on the resulting hierarchy.
9. Report with the device name, the flow, and the artifacts.

## Verification gate

Gate 3. Pass requires all three:

- The flow runs green on a named real device.
- Artifacts exist — a recording of the motion, screenshots at the key beats.
- **For anything the user can judge by eye (motion, timing, feel): the user has seen it and approved.**
  Never self-certify motion. See `flutteryard:motion-from-video` for the feedback loop.

Report honestly:

```
Gate 3 (Maestro)  PASS  iPhone 16 Pro / iOS 18.4, profile mode
                        .maestro/checkout_sheet.yaml — 9 steps green
                        recording: build/maestro/checkout_sheet.mp4
                        user approved on iteration 3
```

## Anti-patterns

- Verifying animation in **debug** mode and reporting the jank as real.
- Tapping by coordinates because the element has no semantics. Add semantics.
- `assertVisible` on the element you just tapped, calling that a verified flow. Assert the *outcome*.
- Sprinkling fixed waits. Maestro auto-waits for the screen to settle; use `waitForAnimationToEnd` or
  `extendedWaitUntil` when you need more, never a blind sleep.
- Declaring motion correct without the user watching it.
