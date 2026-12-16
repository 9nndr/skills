---
name: react-native-pulsar
description: Design and implement haptic feedback in React Native with Pulsar (react-native-pulsar) — pick the right preset from its 151-preset library for a given UI moment, compose custom amplitude/frequency patterns, and wire haptics into buttons, toggles, gestures, sliders, lists and game events. Use this whenever a request mentions haptics, vibration, taptic feedback, react-native-pulsar, Presets.*, usePatternComposer, useRealtimeComposer, or a haptic pattern or preset — and also when someone wants a React Native interaction to feel more physical, tactile, satisfying, responsive or premium, even if they never say the word "haptics".
---

# Pulsar haptics for React Native

Pulsar is Software Mansion's open-source haptics library. `react-native-pulsar` ships 151 hand-designed
presets, a custom-pattern composer, and a realtime composer for gesture-driven haptics. This skill is
verified against **`react-native-pulsar@1.7.0`** (August 2026); where 1.6.x differs it says so.

Two ideas do most of the work here:

**Haptics is music, not vibration.** A phone's LRA actuator works in a narrow band (roughly 80–300 Hz)
and has real inertia — you get no glissandos, no chords, no timbre. What survives the translation from
music is exactly four things: **rhythm** (when the pulses land), **dynamics** (how intensity moves over
time), **articulation** (sharp click vs. soft swell), and **silence** (the gaps, which carry as much
meaning as the pulses). Two pulses 80 ms apart read as *confirmation*; the same two pulses 300 ms apart
read as *resolution*. Same hardware, different sentence.

**Haptics is a learned association.** The brain builds a mapping from a specific sensation to a specific
outcome, so *consistency of mapping beats richness of pattern*. One haptic per semantic outcome, used the
same way app-wide, is worth far more than fifteen clever bespoke patterns. This also means restraint is
functional, not aesthetic: if everything buzzes, nothing signals.

## Step 1 — pick the mechanism

| The moment is… | Use | Why |
|---|---|---|
| A discrete event with a known meaning (tap, toggle, error, success, notification) | **A preset**: `Presets.snap()` | 151 professionally tuned patterns already exist. Reach for a custom pattern only after searching and finding nothing that fits. |
| A discrete event where no preset fits, or the feel is part of the product's identity | **`usePatternComposer`** with a custom `Pattern` | Full control over the amplitude/frequency envelope. |
| Continuous feedback driven by a live value (drag, slider, scrub, pull-to-refresh tension) | **`useRealtimeComposer`** | Amplitude/frequency follow the gesture frame by frame. A fixed pattern can't. |
| The right feel genuinely differs per platform | **`useAdaptiveHaptics`** | Separate iOS and Android configs behind one `play()`. Use sparingly — see the cross-platform section. |

Default to a preset. Presets are cached natively, are worklet-safe, and encode design work you'd
otherwise redo badly.

## Step 2 — find the preset

Search the catalog rather than guessing at names — descriptions are written in use-case language
("ideal for chips, tags, and filters"), so a keyword search usually lands it:

```bash
python3 scripts/find_preset.py "payment success"
python3 scripts/find_preset.py "error" --intensity Bold --duration Short
python3 scripts/find_preset.py --intensity Gentle --shape Peak --max-ms 100
python3 scripts/find_preset.py --show Fanfare      # full record + its pattern JSON
python3 scripts/find_preset.py --axes              # the tag taxonomy, with guidance per tag
```

Results that match *every* keyword rank first; if nothing matches all of them the script says so and
falls back to presets matching any of them. Every preset is tagged on four axes: **Intensity**
(Gentle/Substantial/Bold), **Sharpness** (Soft/Flexible/Rigid), **Shape**
(Peak/Impulses/Solid/Bumps/Saw/Pattern/Ramp), and **Duration** (Impulse <100 ms / Short 100–250 /
Extended 250–600 / Long 600+). When a user describes a feeling ("something soft but noticeable, quite
short"), translate it into axis filters.

### Workhorse presets

Enough for most UI work without a lookup. `references/presets.md` has the full 151 grouped by use case.

| Moment | Preset | ms | Character |
|---|---|---|---|
| Primary CTA / main action | `strike()` | 80 | Confident, decisive |
| Secondary button | `push()` | 90 | Quieter click that doesn't compete |
| Small icon button | `peck()` | 28 | Ultra-short precise tap |
| Ghost / outline button | `wisp()` | 60 | Barely there |
| Chip, tag, filter | `flick()` | 80 | Light and quick |
| List selection / picker tick | `ping()` | 35 | Precise, definitive |
| Toggle, switch, checkbox | `snap()` | 90 | Locked-in selection |
| Toggle **off** specifically | `latch()` | 230 | Reads as deactivation |
| Open a menu or drawer | `thud()` | 160 | Soft, warm acknowledgement |
| Quiet success | `dewdrop()` | 210 | Completed, no attention needed |
| Payment / purchase confirmed | `coinDrop()` | 675 | Playful reward cascade |
| Achievement, level-up | `fanfare()` | 580 | Short burst of triumph |
| Big win / celebration | `triumph()` | 1100 | Overwhelming joy |
| Minor validation error | `wobble()` | 180 | Correction without alarm |
| Hard rejection, access denied | `buzz()` | 350 | Unmistakable |
| Critical error / emergency | `alarm()` | 1130 | Relentless, urgent |
| Destructive / irreversible action | `cleave()` | 250 | High-stakes, no undo |
| Incoming message | `chime()` | 380 | Warm friendly double-tap |
| Ordinary notification | `nudge()` | 180 | Polite double tap |
| Non-critical warning | `blip()` | 200 | Subtle heads-up |
| Incoming call | `summon()` | 500 | Refuses to be ignored |
| Dismiss / transition out | `fadeOut()` | 506 | Graceful drift to silence |
| Camera shutter, scan confirm | `cameraShutter()` | 150 | Satisfying capture click |
| Keyboard key | `keyboardMechanical()` | 55 | Two-stage snap |
| Long-press activation | `coil()` | 650 | Tension rising into certainty |
| Ongoing background activity | `pulse()` | 2000 | Quiet, non-demanding |
| Game impact / collision | `impact()` | 200 | Instant punch |
| Explosion / destruction | `explosion()` | 1000 | Detonation into rumble |

There are also OS-native system haptics — `Presets.System.impactMedium()`,
`Presets.System.notificationSuccess()`, `Presets.System.selection()` and 37 Android-only constants under
`Presets.System.Android.*`. Prefer these when the goal is to *match platform convention* (a picker wheel
that should feel like every other picker wheel). Prefer Pulsar's own presets when the goal is a
consistent, branded feel across both platforms.

**One meaning, one haptic.** Before adding a preset, check what the codebase already uses for that
meaning. Two different success haptics in one app is worse than one mediocre one.

## Step 3 — write the code

```bash
npx expo install react-native-pulsar react-native-worklets
npx expo prebuild        # Expo: generates native projects. There is no config plugin.
```

Requires the New Architecture. It's a TurboModule with native Swift/Kotlin — **it cannot run in Expo Go**;
a development build or bare workflow is required. The Android `VIBRATE` permission is merged in from the
library's own manifest, so nothing to add. `react-native-worklets` is a genuine peer dependency.

In an existing project, check the installed version before writing realtime code —
`npm ls react-native-pulsar` — because the `useRealtimeComposer` API changed between 1.6.x and 1.7.0
(details below).

```ts
import { Presets, Settings, usePatternComposer, useRealtimeComposer,
         useAdaptiveHaptics, HapticSupport } from 'react-native-pulsar';
import type { Pattern } from 'react-native-pulsar';
```

### Presets

Zero-arg, synchronous, `void`, and `'worklet'`-annotated — safe to call directly from Reanimated
worklets and Gesture Handler callbacks on the UI thread, which is what keeps the haptic in sync with the
animation:

```tsx
import { Presets } from 'react-native-pulsar';
import { Gesture } from 'react-native-gesture-handler';

const tap = Gesture.Tap().onEnd(() => {
  Presets.strike();          // no await, no Promise, no return value
});
```

There is **no** `Pulsar.play()`, no `useHaptics()`, no provider, and no initialization step. Import and
call. There is also no way to play a preset by string name and no way to stop an individual preset —
`Settings.stopHaptics()` stops everything.

### Custom patterns

```ts
import { usePatternComposer } from 'react-native-pulsar';
import type { Pattern } from 'react-native-pulsar';

// Hoist it — see the traps section. An inline object re-parses natively on every render.
const submitPattern: Pattern = {
  discretePattern: [
    { time: 0, amplitude: 0.85, frequency: 0.55 },
    { time: 160, amplitude: 0.5, frequency: 0.45 },
  ],
  continuousPattern: { amplitude: [], frequency: [] },
};

function SubmitButton() {
  const { play, stop, parse, isParsed } = usePatternComposer(submitPattern);
  return <Pressable onPress={play} />;
}
```

### Realtime, gesture-driven haptics

The first `set()` starts the continuous haptic; every later `set()` updates it; `stop()` ends it. There
is no separate `start()` call in 1.7.0. The mistake to design out is a gesture path that never reaches
`stop()` — a cancelled gesture leaves the vibration running until the component unmounts, so end it in
`onFinalize` (which fires on cancel as well as on end), not only in `onEnd`:

```tsx
const rt = useRealtimeComposer();

const pan = Gesture.Pan()
  .onUpdate((e) => {
    const amplitude = Math.min(Math.abs(e.translationY) / 200, 1);
    rt.set(amplitude, 0.5);          // starts on the first call, updates after that
  })
  .onFinalize(() => rt.stop());      // covers end *and* cancel
```

`rt.playDiscrete(amp, freq)` fires a single event without touching the continuous one — use it for
detents and tick marks as a value crosses a threshold, and fire it on the *crossing*, not every frame.

There is **one shared native realtime composer**: several `useRealtimeComposer()` hooks in a tree all
drive the same object, so don't run two realtime gestures at once.

**Version note.** `react-native-pulsar@1.6.1` (June 2026) added a `start()` method and made `set()` a
silent no-op until it was called (with an optional `set(amp, freq, startIfNeeded)` escape hatch). 1.7.0
reverted that: `start()` is gone and `set()` auto-starts again. If the project is on 1.6.x, either
upgrade (recommended — 1.7.0 also ships the Jest mock) or call `rt.start()` in the gesture's `onStart`.
Code written for one version fails silently on the other, so check `npm ls react-native-pulsar`.

### Settings

```ts
Settings.preloadPresets(['Strike', 'Snap', 'Buzz']);   // PascalCase strings, not the camelCase methods
Settings.enableHaptics(false);                          // back this with a user-facing app setting
Settings.enableSound(false);                            // Pulsar plays audio in debug builds by default
Settings.stopHaptics();
```

Preloading moves first-play latency to screen entry — worth it for presets on a hot path (a button that
fires on every tap, a game's core loop). Caching is on by default. `Settings.*` methods are **not**
worklet-safe; call them from the JS thread.

The debug-build audio simulation is a real feature, not a bug: it synthesizes a tone from the pattern's
amplitude and frequency so you can hear the shape of a haptic on a simulator.

### Tests

1.7.0 ships a ready-made mock — every preset at any depth is a `jest.fn()`, hooks return mocked methods,
and `getHapticsSupportLevel` returns `ADVANCED_SUPPORT`:

```ts
jest.mock('react-native-pulsar', () => require('react-native-pulsar/jest-mock'));
```

Mocking is required, not optional: the TurboModule lookup throws under Jest. On 1.6.x the mock file
doesn't exist — see `references/api.md` for an inline equivalent.

## Step 4 — compose a custom pattern

Read `references/pattern-design.md` before designing anything non-trivial — it has the envelope
archetypes, worked examples derived from shipped presets, and the physical constraints in full.

```ts
type Pattern = {
  discretePattern: { time: number; amplitude: number; frequency: number }[];
  continuousPattern: {
    amplitude: { time: number; value: number }[];
    frequency: { time: number; value: number }[];
  };
};
```

`time` is **milliseconds from pattern start** (absolute, not deltas, ascending). Every other value is
normalized **0–1** — never Hz, never a percentage. `frequency` means *sharpness*: 0 is round and soft,
1 is crisp and mechanical. Both top-level fields are required; pass empty arrays for the half you don't
need. The engine plays them together, so a discrete event and a continuous envelope can layer sharp taps
over a sustained rumble.

The design procedure that actually works:

1. **Say the sentence out loud.** "That worked, you can stop looking." "Careful — that's permanent."
   "Nearly there." A pattern that isn't saying anything specific will feel like a buzz.
2. **Count the beats.** One pulse is a sound; a sequence is a sentence. Two even pulses = confirmation.
   Three decaying = something settling. Irregular = something wrong.
3. **Place them in time,** and design the gaps deliberately — tight spacing reads urgent, loose reads
   resolved. Keep gaps ≥ 50 ms if the user is meant to *count* the beats (Android's timing precision is
   ~50 ms against iOS's ~5 ms).
4. **Draw the amplitude arc.** Rising = anticipation. Falling = resolution. Flat = ongoing. Rise-then-cut
   = interruption. This arc is what carries emotion; EEG work shows patterns with a moving intensity
   envelope evoke response far more strongly than flat vibration.
5. **Choose sharpness last,** and treat it as colour rather than structure — most Android devices can't
   render it (see below).
6. **Budget the duration** against the interaction: taps < 100 ms, confirmations 150–400 ms,
   celebrations 500–1500 ms. For a *positive reward* moment the researched sweet spot is around
   **400 ms** — shorter doesn't register, longer feels intrusive.
7. **Validate, then feel it.**

```bash
python3 scripts/check_pattern.py my-pattern.json     # also accepts a TS object literal via --stdin
```

It catches reversed timestamps, out-of-range values (the classic `amplitude: 90` for 90%), envelopes that
don't open and close at zero, Android-hostile gaps, and patterns whose meaning lives only in frequency —
and draws the amplitude envelope as ASCII so you can see the shape you actually wrote.

The fastest way to a good custom pattern is usually to start from a shipped one:
`find_preset.py --show Coil` prints its exact pattern JSON, ready to bend.

## Cross-platform reality

iOS has one actuator (the Taptic Engine) across every iPhone and a real composition API in Core Haptics.
Android has whatever actuator the manufacturer chose, and a capability ladder that varies by API level.
Three consequences worth designing around:

**Frequency barely exists on Android.** True frequency control needs API 36+ (`ADVANCED_SUPPORT`); below
that Pulsar approximates it with composition primitives or tick spacing. So carry meaning in **amplitude
and timing**, which are portable, and let frequency add character on top. A pattern that distinguishes
success from error purely by sharpness will be two identical buzzes on most Android phones.

**Timing is ~10× coarser on Android** (~50 ms vs ~5 ms). Fine textures and rapid double-taps that feel
crisp on an iPhone smear together.

**Android fails silently.** An unsupported composition doesn't degrade — it plays nothing at all. Gate
anything elaborate:

```ts
import { Settings, HapticSupport, Presets } from 'react-native-pulsar';

const support = Settings.getHapticsSupportLevel();
if (support >= HapticSupport.STANDARD_SUPPORT) {
  Presets.fanfare();                    // the full designed pattern
} else if (support > HapticSupport.NO_SUPPORT) {
  Presets.System.impactMedium();        // a coarse but reliable stand-in
}
```

`Settings.forceHapticsSupportLevel(level)` (Android only) forces a lower level on a capable device so you
can test the fallback path without owning a cheap phone.

## Traps

Verified against the published package — several of these are mistakes the official docs will lead you
into.

- **`Presets.Success` does not exist.** The docs' own `useAdaptiveHaptics` example still uses it (checked
  August 2026). There is no `Success` key; the call silently resolves to `undefined` and nothing plays.
  Use `Presets.System.notificationSuccess`. Likewise there is no `breathing()` — the preset is `breath()`.
- **Hoist patterns out of the component.** `usePatternComposer` re-parses natively whenever the pattern
  changes *by reference*, so an inline literal re-parses on every render. Module scope or `useMemo`.
- **Every realtime `set()` needs a reachable `stop()`.** Stop in `onFinalize`, not just `onEnd`. And on
  1.6.x specifically, `set()` before `start()` does nothing — no error, no vibration.
- **iOS drops haptics when the app isn't active** (1.7.0). Presets, pattern `play()` and realtime
  `set()`/`playDiscrete()` all return early unless `UIApplication.applicationState == .active`. A haptic
  fired from a background task, a push handler, or mid app-switch plays nothing, by design. Native
  exceptions are caught and logged as `[RNPulsar] Ignored …` rather than thrown.
- **There is no looping API.** No `loop`, `repeat`, or `count` anywhere. Repetition means either building
  the repeats into the pattern's timeline or re-invoking on a timer.
- **`Settings.*` are not worklets** even though presets and composer methods are. Calling them from a
  worklet will crash.
- **`preloadPresets` takes PascalCase** (`'Fanfare'`), while the methods are camelCase (`fanfare()`).
- **Don't fire haptics on every scroll frame or list item.** Throttle to state *changes* — a snap point
  crossed, a threshold passed. Continuous haptics during scrolling drains battery and desensitizes.
- **Give users an off switch.** Wire an app setting to `Settings.enableHaptics(false)` and respect it.
- **Never make haptics the only channel.** For blind and low-vision users it may be the primary one, so
  every important state change should *have* a haptic — but a haptic must always accompany a visual or
  audible signal, never replace it.

## Verify before claiming done

- Run `check_pattern.py` on every custom pattern.
- Confirm each preset name exists: `find_preset.py --show <name>` (typos fail silently at runtime).
- Confirm the realtime code matches the installed version (`npm ls react-native-pulsar`).
- Check the app doesn't now use two different haptics for the same meaning.
- Tell the user what still needs a device: **you cannot judge a haptic from a simulator or a code
  review.** A pattern that's crisp on an iPhone 15 can be mush on a mid-range Android. Recommend testing
  on one of each, and mention `Settings.enableSound(true)` for hearing pattern shapes in the simulator
  meanwhile.

## Reference files

- `references/presets.md` — all 151 core presets grouped by use case, plus the system presets and the
  full tag taxonomy with per-tag guidance. Read when the quick table above doesn't cover the moment.
- `references/pattern-design.md` — envelope archetypes, annotated real patterns, the physics, and worked
  examples. Read before composing a custom pattern.
- `references/api.md` — the complete verified API surface, install details, `Settings`, enums, testing,
  version differences, and documented gaps. Read when you need something beyond the calls shown above.
- `assets/presets.json` — machine-readable records for all 206 RN-available presets, including full
  pattern definitions.
