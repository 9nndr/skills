# Pipeline: reference video → verified motion

> How `motion-from-video` actually runs — the two loops that end at a person, why the hooks go quiet
> here, and why this is the one pipeline an agent structurally **cannot** finish on its own.
>
> Companion to [`figma-to-widget.md`](figma-to-widget.md). Read that one first if you want the
> contrast; it's the pipeline where machinery does almost all the deciding. This is the one where it
> can't.

**The worked example throughout:** a cart sheet entrance — scrim, slide, content fade, staggered items.

---

## 1. The one thing that makes this different

Every other pipeline in FlutterYard ends when a command exits 0. This one ends when **you say so.**

```mermaid
flowchart LR
  subgraph machine["What a tool can settle"]
    G0["Gate 0<br/>dart analyze"]
    G1["Gate 1<br/>goldens + a11y"]
    G5["Gate 5<br/>frame timings"]
  end

  subgraph human["What only you can settle"]
    G3["Gate 3<br/><b>does the motion feel right?</b>"]
  end

  machine --> G3
  G3 -.->|"awaiting-you"| G3
  G3 --> done(["Done"])

  classDef h stroke-width:3px
  class G3,done h
```

The reason is stated at the top of the skill:

> A golden sees one frame; a passing widget test says nothing about whether the spring feels right.

So a golden **cannot** be substituted. The `maestro` skill is explicit that if the MCP server is
unreachable you report Gate 3 **SKIPPED** — you do not run a golden instead and call the motion
verified, because *they do not test the same thing.*

This is why the viewer has an `awaiting-you` state at all. It exists for this pipeline.

---

## 2. The cast

| # | Part | Kind | Owns |
|---|---|---|---|
| 1 | [`.flutteryard/profile.md`](onboard.md) | state | `maestro.present`, `maestro.mcp`, `maestro.example_app` — the runnable app Maestro drives |
| 2 | `.flutteryard/design-system.md` | state | **Motion tokens live here too** — durations and curves |
| 3 | `.flutteryard/motion/<name>.md` | artifact | **The motion spec.** Written in step 2, confirmed by you before any code exists |
| 4 | `motion-from-video` | skill | The 5-step loop and the human protocol |
| 5 | `references/motion-analysis.md` | reference | ffmpeg commands, the easing-from-frames table, the mechanism decision table |
| 6 | `maestro` | skill | Gate 3's mechanics — devices, selectors, recording |
| 7 | `references/flows.md` | reference | Flow YAML, the command inventory, selector ranking |
| 8 | `flutter-motion-engineer` | agent | The builder. Cannot review its own work, and **cannot certify its own motion** |
| 9 | `ffmpeg` / `ffprobe` | external | Frame extraction and the side-by-side comparison |
| 10 | Maestro MCP | external | The device. **Without it there is no Gate 3** |

Note items 3, 9 and 10. This pipeline depends on things outside the repo, and it is designed to fail
loudly rather than quietly when they're absent.

---

## 3. Preflight

| Check | If missing |
|---|---|
| `.flutteryard/profile.md` + fresh `design-system.md` | `onboard` / `design-system` |
| **Maestro MCP reachable** | **Say so up front.** Let the user decide whether to proceed knowing the result can't be verified |
| A runnable target — the app or an `example/` | Build a minimal example app first; you need something Maestro can drive in isolation |
| `ffmpeg` / `ffprobe` | `brew install ffmpeg` |

The Maestro check is a *disclosure*, not a hard stop. You may still want the implementation. What you
may not have is the claim that it works.

---

## 4. Why the hooks are quiet here

In `figma-to-widget`, six hooks fire constantly. Here, most of the pipeline happens where no hook can
see it — in ffmpeg output, on a simulator, and in your judgement.

| Hook | In this pipeline |
|---|---|
| `dart-format-analyze` | Fires normally on every Dart write. **Gate 0 still holds** |
| `widget-structure` | Fires normally — one widget per file still applies to animated widgets |
| `require-story-for-widget` | Fires — the animation's *static states* still need a story |
| `widget-gate` | Refuses the finish if those static states lack stories or goldens |
| `stop-gate` | Refuses the finish on a red analyzer |
| `observe-command` | **The interesting one.** Sees `maestro` and `ffmpeg` actually run, and classifies both as Gate 3 activity |
| `block-generated-edit` | Rarely relevant |

So the hooks still enforce Gates 0 and 1 underneath. What they cannot do is close Gate 3.

`observe-command` classifies:

```bash
*"maestro "*)              GATE=3   "Maestro on device"
*"ffmpeg"*|*"ffprobe"*)    GATE=3   "frame analysis"
```

That records Gate 3 **activity** — real commands that genuinely ran. It does not record a Gate 3
**verdict**. The viewer draws that line deliberately, and this is the pipeline where the distinction
carries the most weight: a recording existing is not the motion being right.

---

## 5. The five steps

### Step 1 — Analyse the reference. **Do not start coding.**

If the motion is in Figma, prefer it — `get_motion_context` returns actual keyframes and easing.
Measured data beats inference from pixels.

Otherwise, decompose the video:

```bash
ffprobe -v error -show_entries format=duration -of csv=p=0 ref.mp4
ffmpeg -i ref.mp4 -vf fps=60 build/motion/ref/%04d.png     # 60fps ⇒ ~16.7ms per frame
```

Then **look at the frames** and derive six things:

| Derive | Why it matters |
|---|---|
| Total duration | 250 ms and 400 ms feel completely different |
| Phases | Most motion is 2–4. **Overlap is what makes motion feel designed** |
| Properties animating | Opacity, translate, scale, rotation, colour, size, blur, radius |
| Easing | Read from position-over-time across frames |
| Stagger | Per-item delay in list/grid entrances |
| Trigger **and cancel** | The half-swipe that snaps back is part of the spec |

Easing is read off the frames mechanically, not guessed:

| Delta pattern over time | Curve |
|---|---|
| Constant | `linear` — rare in good design |
| Large → small | **ease-out** — the default for entrances |
| Small → large | **ease-in** — things leaving the screen |
| Small → large → small | **ease-in-out** — between two on-screen positions |
| **Passes the target, comes back** | **spring / overshoot** — `easeOutBack` or `SpringSimulation`, never a plain cubic |
| Overshoots several times, decaying | Underdamped spring — must be a `SpringSimulation` |

### Step 2 — Write the spec, and get it confirmed → **human loop #1**

Write `.flutteryard/motion/<name>.md` and show it to you **before writing code.**

```markdown
# Cart sheet — entrance

Total 420ms. Trigger: tap #cart_open_button. Cancel: drag down >30% → reverse at 200ms.

| Phase   | Property     | From → To     | Start | Dur   | Curve                 |
|---------|--------------|---------------|-------|-------|-----------------------|
| scrim   | opacity      | 0 → 0.4       | 0ms   | 120ms | easeOut               |
| sheet   | translateY   | 100%h → 0     | 80ms  | 280ms | easeOutCubic          |
| sheet   | radius (top) | 0 → radius.lg | 80ms  | 200ms | easeOut               |
| content | opacity      | 0 → 1         | 300ms | 120ms | easeIn                |
| items   | translateY   | 12 → 0        | 300ms | 180ms | easeOut, 40ms stagger |

Uncertain: the sheet may overshoot ~4px at 340ms — hard to tell at 60fps. Flagging for review.
```

That last line is the point of the step:

> A confident spec with an invented easing curve is worse than one that flags the ambiguity.

**Why this loop exists at all:** correcting a table costs a minute; correcting an implementation costs
an hour. It is cheaper to be wrong here than anywhere else in the pipeline.

### Step 3 — Implement

The mechanism is *chosen*, from a decision table, not defaulted to:

| Reference shows | Use |
|---|---|
| One property, on state change | `AnimatedContainer` / `AnimatedOpacity` / `AnimatedAlign` |
| One property, custom control | `TweenAnimationBuilder` |
| **Several properties, overlapping phases** | **One `AnimationController` + `Interval` per phase** |
| Content swap | `AnimatedSwitcher` (set a `Key` or it won't animate) |
| List insert/remove | `AnimatedList` / `SliverAnimatedList` |
| Element persists across routes | `Hero`, or a custom `PageRouteBuilder` |
| Gesture-driven, interruptible | Controller driven by the gesture + `animateWith(SpringSimulation)` |
| Overshoot / bounce | `SpringSimulation`, or `easeOutBack` for a mild one |
| Staggered entrance | One controller, `Interval(i*stagger, i*stagger + dur)` per child |
| Illustrated / vector | Lottie or Rive — **ask before adding the dependency** |

**One controller, not several.** Several controllers drift apart the moment the animation is
interrupted — which is exactly the case step 4 tests.

Six non-negotiables, each with a reason that isn't taste:

| Rule | Why |
|---|---|
| Durations and curves from **motion tokens** | A scattered `Duration(milliseconds: 280)` is the same defect as a hardcoded colour |
| **Always `dispose()` the controller** | `close_sinks` and `cancel_subscriptions` are `error` in [`analysis_options.flutteryard.yaml`](../../shared/analysis_options.flutteryard.yaml) — so Gate 0 catches the leak |
| **Interruptible by default** | Grab it mid-flight and it must continue from its current value, never jump |
| Overshoot means a spring | Do not fake one with a long `easeOut` |
| Honour `MediaQuery.disableAnimations` | **Reduced motion is a health accommodation.** Provide a real alternative path — a cross-fade or an instant change — not just a shorter duration |
| Semantics on the trigger | So Maestro can reach it in step 4 |

That last one is load-bearing, and it's the pipeline's cleverest connection — see §6.

The animated widget still gets a Widgetbook story (**Gate 1**) for its *static* states: start, end,
and any mid-animation state worth pinning. Reduced motion gets a scenario too.

### Step 4 — Run it on a device and record it → **Gate 3**

Via the `maestro` skill:

1. `list_devices` → boot a device from the profile. **`flutter run --profile`.**
2. `open_maestro_viewer` so you can watch live.
3. `inspect_screen` → read the real hierarchy, never guess a selector.
4. Flow: reach the state → `startRecording` → trigger → `waitForAnimationToEnd` → `takeScreenshot` at
   each phase boundary → `stopRecording`.
5. **Also test the interruption** — trigger, then cancel mid-flight.

Once green, the flow is saved under `.maestro/` — *a verified flow is a regression test you get for free.*

#### Profile mode is not a detail

> Debug builds run unoptimised with assertions on; they drop frames the user will never see and hide
> jank the user will.

Judging an animation in debug mode produces **false findings in both directions** — you chase jank
that doesn't exist and ship jank that does. The agent's own boundary says: *profile mode or don't report.*

Related and specific to release/profile: if a transition stutters only the *first* time, that's
**shader compilation**, not your curve.

#### The cancel path

Test it explicitly, because:

> This is where most implementations fall apart and where no golden will ever help you.

### Step 5 — Compare, ask, loop → **human loop #2**

Build the comparison **mechanically**. Comparing two videos from memory is not comparison:

```bash
# stack reference and actual into one clip
ffmpeg -v error -i ref.mp4 -i build/motion/actual.mp4 \
  -filter_complex "[0:v]scale=360:-1[a];[1:v]scale=360:-1[b];[a][b]hstack" \
  build/motion/compare.mp4

# contact sheets at matched timestamps, for the phase boundaries
ffmpeg -v error -i ref.mp4 -vf "fps=20,scale=240:-1,tile=6x4" build/motion/ref_sheet.png
```

Then every iteration follows the same four beats:

1. **Send** the recording and the side-by-side (`SendUserFile`).
2. **State what you measured** — "sheet settles at 360 ms vs reference 340 ms". A number, not "looks close".
3. **Ask for the verdict** (`AskUserQuestion`), offering the real axes:
   - *Approved — ship it*
   - *Timing off* — too fast / too slow / wrong phase overlap
   - *Easing off* — needs more/less overshoot, wrong curve feel
   - *Structure wrong* — wrong properties animating, wrong trigger
4. **Apply and re-run** steps 4–5.

> Do not stop early and do not self-certify. "Looks close enough to me" is not a pass.

#### The circuit breaker

If iteration 5 arrives without convergence, the skill **stops and proposes a different approach**
rather than grinding the same knob. The named suspicion is specific:

> the reference is probably a spring and you've been fitting cubics.

That is a real failure mode with a real diagnosis, not a generic "ask for help" escape hatch.

---

## 6. The semantics two-for-one

The connection worth internalising, because it links three parts of the kit that look unrelated.

**Maestro is black-box.** It drives the device through the same accessibility tree a screen reader
uses. Which means:

> **A widget with no semantics is invisible to Maestro.** `Key` and `ValueKey` are Flutter-internal
> and do **not** appear in the accessibility tree.

```dart
Semantics(
  identifier: 'cart_open_button',   // → resource-id (Android) / accessibilityIdentifier (iOS)
  label: 'Open cart',               // → what a screen reader announces
  button: true,
  child: ...,
)
```

```yaml
- tapOn:
    id: "cart_open_button"          # target the stable identifier, never display text
```

So one `Semantics` widget simultaneously:

```
accessibility  →  a screen-reader user can operate it
Gate 1         →  labeledTapTargetGuideline passes
Gate 3         →  Maestro can find and drive it
```

And the corollary, which reframes a whole class of complaint:

> If a widget is hard to target in Maestro, that is usually an **accessibility defect**, not a testing
> inconvenience — fix the widget, don't reach for coordinates.

---

## 7. The gates

| Gate | Applies | Settled by |
|---|---|---|
| **0** Static | Always | `dart-format-analyze` per write, `stop-gate` at finish. Catches an undisposed controller via the lint baseline |
| **1** Widgetbook | The animation's **static** states | `widget-structure` per write, `widget-gate` at finish |
| **3** Maestro | **The motion** | Flow green on a named device **+ artifacts + your explicit approval** |
| **5** Perf | If it animates a scrollable or heavy subtree | Frame timings in profile mode — any frame over 16.7 ms is visible jank |

Gate 3 passes only when **all three** hold:

1. The flow runs green on a **named** real device.
2. Artifacts exist — a recording, screenshots at the key beats.
3. **You have seen it and approved.**

```
Gate 1 (Widgetbook)  PASS  6 goldens — closed, mid, open × light/dark
Gate 3 (Maestro)     PASS  iPhone 16 Pro / iOS 18.4, profile mode
                           .maestro/cart_sheet.yaml green, incl. mid-flight cancel
                           recording: build/motion/actual.mp4
                           USER APPROVED on iteration 3
Gate 5 (Perf)        PASS  no frames >16.7ms during the transition (profile mode)
```

> If the user never approved, the gate is **not** passed. Report it as open, not as done.

---

## 8. What you see while it runs

```bash
tools/fy-viewer.sh ~/code/your-app          # → http://localhost:4321
```

The state this pipeline is built around:

```bash
tools/fy-event.sh gate 3 awaiting-you "iteration 2 — timing or easing?"
```

`awaiting-you` is not "in progress" and not "blocked". It means **the work is complete and the
verdict is yours** — and the viewer shows it rather than burying it in scrollback, which is the
entire reason the gate board exists.

A typical run's event stream:

| Event | From |
|---|---|
| `skill motion-from-video` · `agent flutter-motion-engineer` | the skill, via `fy-event` |
| `check` observed — `ffmpeg`, gate 3, "frame analysis" | `observe-command` |
| `step "spec written — awaiting confirmation"` | the skill |
| `file.write` + `check name=analyze gate=0` | `dart-format-analyze` |
| `note hook=require-story-for-widget gate=1` | the hook |
| `check` observed — `maestro`, gate 3, "Maestro on device" | `observe-command` |
| **`gate 3 awaiting-you`** | the skill |
| `gate 3 pass "user approved on iteration 3"` | the skill, *after you say so* |

---

## 9. Anti-patterns

Straight from the skill, each mapping to a step above:

| Anti-pattern | Violates |
|---|---|
| Coding before the spec is confirmed | Step 2 |
| Judging motion in **debug** mode | Step 4 — false findings both directions |
| Never testing the interruption/cancel path | Step 4 — where implementations actually fail |
| Faking a spring with a long `easeOut` | Step 3 — the decision table |
| Hardcoded durations instead of motion tokens | Step 3 |
| Declaring "matches the reference" without you having seen it | Step 5 — the exit condition |
| Silently giving up on a mismatch and shipping what you got | Step 5 — say so instead |
| Tapping by coordinates because there's no semantics | §6 — that's an a11y defect |
| `assertVisible` on the element you just tapped | Assert the **outcome**, not that something moved |
| Sprinkling fixed waits | Use `waitForAnimationToEnd`, never a blind sleep |

---

## 10. The one-paragraph version

You give it a reference video. It measures the motion with ffmpeg instead of inferring it — duration,
phases, properties, easing read off the frame deltas, stagger, and the cancel path — and writes a spec
table that flags what it could not determine. **It shows you that table before writing any code**, and
waits. Once confirmed, it implements with one controller and `Interval`s so the phases can't drift
apart, from motion tokens, disposed, interruptible, with a real reduced-motion path and semantics on
the trigger. It boots a real device in **profile mode**, drives it through Maestro, records the
motion *including the mid-flight cancel*, and builds a side-by-side against the reference with
ffmpeg. Then it sends you the comparison, tells you what it measured in milliseconds, and asks for
your verdict. It applies your feedback and runs the loop again. If five iterations haven't converged
it stops and proposes a different approach instead of grinding. The gate closes when **you** say the
motion is right — and if you never did, it reports Gate 3 as open, not as done.

**A claim is not a result — and for motion, neither is a passing test.**
