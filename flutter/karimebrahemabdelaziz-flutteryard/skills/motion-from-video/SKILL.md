---
name: motion-from-video
description: Build a Flutter animation, transition, or interaction from a reference video (or Figma motion), then verify it on a real simulator via Maestro and iterate with the user until they approve. Use when given a video/screen-recording of an animation to replicate, when asked to build a transition, gesture, or micro-interaction, or when motion "doesn't feel right" and needs tuning against a reference.
allowed-tools: Bash, Read, Grep, Glob, Write, Edit
---

# motion-from-video — replicate motion, then prove it on a device

Motion cannot be verified by a test. A golden sees one frame; a passing widget test says nothing
about whether the spring feels right. The only honest verification is: **run it on a device, record
it, put it next to the reference, and ask the human.**

So this skill is a loop with a person in it, and it does not end until they say it's done.

## When this applies

- A video/screen recording of an animation to replicate.
- A Figma node with motion (`get_motion_context`) to implement.
- "The transition feels off" — tuning against a reference.

## Prerequisites

- `.flutteryard/profile.md` and a fresh `.flutteryard/design-system.md`.
- **Maestro MCP reachable** — Gate 3 is the whole point. If it isn't, say so up front and let the
  user decide whether to proceed knowing the result can't be verified.
- A runnable target: the app, or an `example/` app. If neither exists, build a minimal example app
  first — you need something Maestro can drive in isolation.
- `ffmpeg`/`ffprobe` for frame analysis (`brew install ffmpeg`).

## Step 1 — Analyse the reference (do not start coding)

If the motion exists in Figma, prefer it: `get_motion_context` returns actual keyframes and easing
curves. Measured data beats inference from pixels.

Otherwise, decompose the video. See `references/motion-analysis.md` for the exact commands.

```bash
ffprobe -v error -show_entries format=duration -of csv=p=0 ref.mp4
ffmpeg -i ref.mp4 -vf fps=60 build/motion/ref/%04d.png     # 60fps = ~16.7ms per frame
```

Then **look at the frames** and derive:

- **Total duration** — frame count ÷ fps. Be precise; 250 ms and 400 ms feel completely different.
- **Phases** — most motion is 2–4 phases (e.g. scrim fades 0–120 ms, sheet slides 80–360 ms with
  60 ms overlap, content fades in 300–420 ms). Overlap is what makes motion feel designed.
- **Properties animating** — opacity, translate, scale, rotation, colour, size, blur, corner radius.
- **Easing** — from position-over-time across frames: linear, ease-out (fast start, slow end),
  ease-in-out, or **overshoot/settle** (passes the target and comes back → a spring, not a curve).
- **Stagger** — per-item delay in list/grid entrances.
- **What triggers it and what cancels it** — the half-swipe that snaps back is part of the spec.

## Step 2 — Write the motion spec, and get it confirmed

Write `.flutteryard/motion/<name>.md` and **show it to the user before writing code.** Correcting a
spec costs a minute; correcting an implementation costs an hour.

```markdown
# Cart sheet — entrance

Total 420ms. Trigger: tap #cart_open_button. Cancel: drag down >30% → reverse at 200ms.

| Phase   | Property        | From → To        | Start | Dur   | Curve            |
|---------|-----------------|------------------|-------|-------|------------------|
| scrim   | opacity         | 0 → 0.4          | 0ms   | 120ms | easeOut          |
| sheet   | translateY      | 100%h → 0        | 80ms  | 280ms | easeOutCubic     |
| sheet   | radius (top)    | 0 → radius.lg    | 80ms  | 200ms | easeOut          |
| content | opacity         | 0 → 1            | 300ms | 120ms | easeIn           |
| items   | translateY      | 12 → 0           | 300ms | 180ms | easeOut, 40ms stagger |

Overshoot: none. Reference: ref.mp4 (0:02.1–0:02.5).
Uncertain: the sheet may overshoot ~4px at 340ms — hard to tell at 60fps. Flagging for review.
```

State what you could not determine. A confident spec with an invented easing curve is worse than one
that flags the ambiguity.

## Step 3 — Implement

Choose the mechanism deliberately — see `references/motion-analysis.md` for the decision table:

- One property, simple curve → **implicit** (`AnimatedContainer`, `AnimatedOpacity`, `TweenAnimationBuilder`).
- Multiple coordinated properties, phases, or reversal → **`AnimationController` + `Interval`s**.
  Phase overlap is expressed with `Interval(begin, end, curve: ...)` on a single controller.
- Gesture-driven and interruptible → controller driven by the gesture, `AnimationController.animateWith`
  / spring simulation. **Interruptibility is a requirement, not a nicety** — a user who grabs a
  moving sheet must not see it jump.
- Overshoot/settle → `SpringSimulation` or `Curves.easeOutBack`. Do not fake a spring with a long ease.
- Shared element across routes → `Hero`, or a custom `PageRouteBuilder` transition.
- Complex illustrated motion → Lottie/Rive. **Ask first**; it's a dependency and an asset pipeline.

Non-negotiables:

- Durations and curves come from **tokens** where the design system defines them
  (`motion.durationMedium`, `motion.easeStandard`). Hardcoded `Duration(milliseconds: 280)` scattered
  through widgets is the same defect as a hardcoded colour.
- **Always `dispose()` the controller.** `close_sinks`/`cancel_subscriptions` are errors in the
  FlutterYard lint baseline for a reason.
- Respect `MediaQuery.disableAnimations` / `AccessibleNavigation` — users who ask for reduced motion
  must get it. Provide a non-animated path, don't just shorten the duration.
- Semantics on the trigger, so Maestro can drive it in step 4.

Widgets still get Widgetbook stories (Gate 1) for their static states — start, end, and any
mid-animation state worth pinning.

## Step 4 — Run it on a device and record it (Gate 3)

Via `flutteryard:maestro`:

1. `list_devices` → boot a device from the profile. **`flutter run --profile`** — debug mode misreports
   motion in both directions.
2. `open_maestro_viewer` so the user can watch live.
3. Flow: reach the state → `startRecording` → trigger → `waitForAnimationToEnd` → `takeScreenshot` at
   each phase boundary → `stopRecording`.
4. **Also test the interruption**: trigger, then cancel mid-flight. This is where most implementations
   fall apart and where no golden will ever help you.

## Step 5 — Compare, then ask the user. Loop.

Build the comparison mechanically — do not eyeball a video against a memory:

```bash
# same normalised timestamps from both, side by side
ffmpeg -i build/motion/actual.mp4 -vf fps=60 build/motion/act/%04d.png
# contact sheet at phase boundaries — see references/motion-analysis.md
```

Then, every iteration:

1. Send the user the recording and the side-by-side contact sheet (`SendUserFile`).
2. State what you changed and what you measured — "sheet settles at 360 ms vs reference 340 ms".
3. **Ask for their verdict with `AskUserQuestion`**, offering the likely axes:
   - *Approved — ship it*
   - *Timing off* (too fast / too slow / wrong phase overlap)
   - *Easing off* (needs more/less overshoot, wrong curve feel)
   - *Structure wrong* (wrong properties animating, wrong trigger)
4. Apply the feedback, re-run steps 4–5.

**Do not stop early and do not self-certify.** "Looks close enough to me" is not a pass. The loop ends
when the user says it's done — that is the literal exit condition.

If you hit iteration 5 without convergence, say so and propose changing approach (e.g. the reference
is a spring and you've been fitting cubics) rather than grinding the same knob.

## Verification gate

Gate 1 for the widgets' static states, **Gate 3 for the motion**, Gate 5 if it animates a scrollable
or a heavy subtree.

```
Gate 1 (Widgetbook)  PASS  6 goldens — closed, mid, open × light/dark
Gate 3 (Maestro)     PASS  iPhone 16 Pro / iOS 18.4, profile mode
                           .maestro/cart_sheet.yaml green, incl. mid-flight cancel
                           recording: build/motion/actual.mp4
                           USER APPROVED on iteration 3
Gate 5 (Perf)        PASS  no frames >16.7ms during the transition (profile mode)
```

If the user never approved, the gate is **not** passed. Report it as open, not as done.

## Anti-patterns

- Coding before the spec is confirmed.
- Judging motion in debug mode.
- Never testing the interruption/cancel path.
- Faking a spring with a long `easeOut`.
- Hardcoded durations instead of motion tokens.
- Declaring "matches the reference" without the user having seen it.
- Silently giving up on a mismatch and shipping what you got.
