# Designing custom haptic patterns

Read this before composing anything more involved than a single tap. It covers what the hardware can
actually do, the conventions the 151 shipped presets follow, and a procedure that produces patterns that
mean something.

## Contents

- [What the hardware can do](#what-the-hardware-can-do)
- [What translates from music](#what-translates-from-music)
- [The pattern format](#the-pattern-format)
- [The two channels, and how shipped presets use them](#the-two-channels-and-how-shipped-presets-use-them)
- [Envelope archetypes](#envelope-archetypes)
- [Annotated real patterns](#annotated-real-patterns)
- [The design procedure](#the-design-procedure)
- [Worked example](#worked-example)
- [Designing for Android without ruining iOS](#designing-for-android-without-ruining-ios)
- [Realtime patterns](#realtime-patterns)
- [Numbers worth knowing](#numbers-worth-knowing)

## What the hardware can do

Sound is air vibrating; touch is skin vibrating. Same physical phenomenon, different membrane. That
similarity is why musical thinking transfers — but the transfer is lossy, and knowing exactly where it
breaks down saves a lot of wasted design effort.

A speaker covers 20 Hz–20 kHz. A phone's haptic actuator covers roughly **80–300 Hz**, where Pacinian
receptors dominate. Below about 16–32 Hz you feel *flutter* — a series of distinct rhythmic beats rather
than a tone. Above that it fuses into continuous vibration. That's the whole expressive range.

An LRA (linear resonant actuator) is a metal mass on a spring. It has **one resonant frequency**, and
output weakens as you move away from it. It also has **inertia** — it takes time to spin up and to stop.
Consequences you have to design around:

- **No glissandos, no chords, no timbre.** Pitch is not a usable expressive dimension.
- **Attacks aren't instant.** This is why every shipped preset opens with a ramp from 0 over ~5–8 ms
  rather than starting at full amplitude.
- **Very fast sequences blur.** The mass can't stop and restart arbitrarily quickly.

What you're left with is rhythm, dynamics, articulation and silence. That's a smaller palette than it
sounds — it's roughly the palette a drummer has, and drummers manage to be expressive.

## What translates from music

**Rhythm** — the timing of impulses and the gaps between them. Regular patterns feel safe and
confirming; syncopated or irregular ones feel surprising, energetic, or wrong. This is why success is
typically a clean even double-pulse and error is faster and less even: you feel the difference before you
consciously process it.

**Tempo** — how fast the sequence plays out. Fast reads urgent (incoming call, critical alert). Slow
reads resolved (timer complete, long process finished).

**Dynamics** — crescendo and diminuendo, i.e. intensity moving over time. This is the single strongest
emotional lever you have. EEG research finds patterns with adaptive intensity evoke emotional response
far more effectively than flat constant vibration. A flat 300 ms buzz and a 300 ms pattern that swells
and releases use identical hardware and feel completely different.

**Articulation** — perceived hardness. A sharp impulse is a click and reads as a decision point; a soft
one is ambient and reads as background. Sharp = confirmation. Soft = secondary.

**Silence** — a pause is a compositional element, not the absence of one. The gap between two pulses is
what determines whether they read as one urgent event or two resolved ones. Design the pauses as
deliberately as the pulses.

## The pattern format

```ts
type Pattern = {
  discretePattern: {
    time: number;        // ms from pattern start, absolute, ascending
    amplitude: number;   // 0-1 intensity
    frequency: number;   // 0-1 sharpness
  }[];
  continuousPattern: {
    amplitude: { time: number; value: number }[];   // envelope control points
    frequency: { time: number; value: number }[];
  };
};
```

- `time` is **absolute milliseconds from the start**, not a delta from the previous event.
- Every other number is **normalized 0–1**. Not Hz. Not a percentage. `amplitude: 90` is the most common
  mistake and it fails silently.
- `frequency` means **sharpness**: 0 is round, dull, cushioned; 1 is crisp, tight, mechanical.
- **Both top-level fields are required.** To use only one, pass empty arrays for the other:
  `continuousPattern: { amplitude: [], frequency: [] }`.
- Control points are interpolated between — you're drawing a piecewise-linear envelope, so two points
  define a ramp and you need an intermediate point to hold a level.

## The two channels, and how shipped presets use them

The docs say the engine plays `discretePattern` and `continuousPattern` **simultaneously**, so you can
layer sharp taps over a sustained rumble. That's true, but it's not how the preset library mostly uses
them, and the library's convention is worth copying.

Of the 151 shipped core presets: **99 define both**, 45 are discrete-only, 7 are continuous-only.

In almost every "both" case the two channels describe **the same gesture**, not two different layers —
the discrete events mark the onsets, and the continuous envelope draws the same shape around them. Look
at `dewdrop`: discrete events at 0 ms and 130 ms, and an amplitude envelope that peaks at 8 ms and
130 ms. Same rhythm, stated twice.

The practical reason to follow this: it degrades well. Devices that render a smooth envelope get the
shape; devices that can only fire discrete events still get the attacks and the rhythm. A pattern that
puts its meaning *only* in the continuous envelope loses that meaning on weaker Android hardware.

So: **discrete-only** for clicks and counted rhythms; **both, mirroring each other** for anything with a
sustained body; **continuous-only** rarely, and only for smooth swells where individual onsets would be
wrong.

## Envelope archetypes

These are the shapes that carry meaning. Times are illustrative — scale to your duration budget.

**Impulse** — one event, done. Buttons, ticks, selections.
```
amplitude: [{t:0,v:0}, {t:4,v:0.65}, {t:35,v:0}]
```

**Attack-decay (Peak)** — a hit that rings out briefly. The workhorse for taps with weight.
```
amplitude: [{t:0,v:0}, {t:5,v:0.72}, {t:40,v:0.2}, {t:80,v:0}]
```

**Even double (confirmation)** — two equal beats, evenly spaced. Reads as "yes, done."
```
discrete: [{t:0,a:0.8,f:0.5}, {t:120,a:0.8,f:0.5}]
```

**Decaying triple (resolution)** — three beats losing energy. Reads as something settling or ending.
```
discrete: [{t:0,a:1,f:0.3}, {t:75,a:0.7,f:0.2}, {t:150,a:0.5,f:0.1}]   // this is `afterglow`
```

**Crescendo (anticipation)** — rising amplitude, often with rising sharpness. Charging, building,
levelling up. Pair with a payoff at the end or it feels unfinished.
```
amplitude: [{t:0,v:0}, {t:50,v:0.15}, {t:400,v:0.3}, {t:570,v:0.4}, {t:590,v:0}, {t:600,v:1}, {t:650,v:0}]
```

**Diminuendo (release)** — falling amplitude. Dismissal, fade-out, tension releasing.
```
amplitude: [{t:0,v:0}, {t:5,v:0.9}, {t:150,v:0.65}, {t:250,v:0.3}, {t:350,v:0}]   // this is `buzz`
```

**Sustain (ongoing)** — hold a level. Needs at least three points: rise, hold, fall.
```
amplitude: [{t:0,v:0}, {t:60,v:0.45}, {t:800,v:0.45}, {t:900,v:0}]
```

**Irregular (error)** — uneven spacing and uneven amplitudes. The *unevenness* is the signal; a
mathematically regular error pattern reads as a notification.
```
discrete: [{t:0,a:1,f:0.9}, {t:60,a:0.5,f:0.7}, {t:200,a:0.9,f:0.85}]
```

## Annotated real patterns

Straight from the shipped library. `find_preset.py --show <name>` prints any of them.

**`ping` — 35 ms, Substantial/Rigid/Impulses/Impulse.** The minimum viable haptic. One discrete event, and
an envelope that exists purely to shape its attack and release.
```json
{ "discretePattern": [{ "time": 0, "amplitude": 0.65, "frequency": 0.72 }],
  "continuousPattern": {
    "amplitude": [{"time":0,"value":0},{"time":4,"value":0.65},{"time":35,"value":0}],
    "frequency": [{"time":0,"value":0.72},{"time":35,"value":0.68}] } }
```
Note the 4 ms attack and the almost-flat frequency line. Sharpness is set once and left alone — that's
typical, and it's what makes the preset survive on Android.

**`rebound` — 80 ms, Bold/Rigid/Impulses/Impulse.** Two events, equal amplitude, *falling* sharpness.
```json
{ "discretePattern": [{ "time": 0, "amplitude": 1, "frequency": 1 },
                      { "time": 80, "amplitude": 1, "frequency": 0.3 }],
  "continuousPattern": { "amplitude": [], "frequency": [] } }
```
The second hit is equally strong but much duller, which is what makes it read as a bounce rather than
two taps. Discrete-only, so it costs nothing and works everywhere.

**`buzz` — 350 ms, Bold/Rigid/Ramp/Extended.** Rejection. One hard attack, then a long decay.
```json
{ "discretePattern": [{ "time": 0, "amplitude": 0.9, "frequency": 0.85 }],
  "continuousPattern": {
    "amplitude": [{"time":0,"value":0},{"time":5,"value":0.9},{"time":100,"value":0.85},
                  {"time":150,"value":0.65},{"time":250,"value":0.3},{"time":350,"value":0}],
    "frequency": [{"time":0,"value":0.85},{"time":350,"value":0.8}] } }
```
The discrete event doubles the envelope's attack so the initial hit lands even where the envelope
doesn't render. High sharpness throughout is what makes it feel hostile rather than warm.

**`coil` — 650 ms, Substantial/Flexible/Peak/Long.** Tension and release, and the best illustration of
using silence structurally.
```json
{ "discretePattern": [{ "time": 0, "amplitude": 0.2, "frequency": 0.4 },
                      { "time": 600, "amplitude": 1, "frequency": 0.7 }],
  "continuousPattern": {
    "amplitude": [{"time":0,"value":0},{"time":50,"value":0.15},{"time":200,"value":0.2},
                  {"time":400,"value":0.3},{"time":570,"value":0.4},{"time":590,"value":0},
                  {"time":600,"value":1},{"time":650,"value":0}],
    "frequency": [{"time":0,"value":0.3},{"time":570,"value":0.5},
                  {"time":600,"value":0.8},{"time":650,"value":0.8}] } }
```
A 570 ms slow build to only 0.4, then a **10 ms drop to zero**, then a full-amplitude spike. That
momentary silence at 590 ms is what makes the payoff land — without it the spike is just a louder part of
the ramp. Sharpness rises alongside amplitude so the release feels crisper than the build.

## The design procedure

1. **Write the sentence.** Literally state what the haptic says: *"That worked, you can stop looking."*
   *"Careful — that's permanent."* *"Almost there."* If you can't write the sentence, you'll produce a
   generic buzz. Everything below follows from the sentence.

2. **Choose the number of beats and why.** One = an event. Two even = confirmation. Two uneven = a bounce
   or a bump. Three decaying = resolution. Three rising = escalation. Four+ = a rhythm the user will
   perceive as texture rather than count.

3. **Place them in time.** Tight (< 120 ms apart) reads as one urgent gesture; loose (> 200 ms) reads as
   separate deliberate beats. Keep gaps at **50 ms or more** wherever the user is meant to distinguish
   the beats, because Android's timing precision is ~50 ms. Sub-50 ms clusters are fine as texture.

4. **Draw the amplitude arc.** Pick an archetype above and adapt it. This is where the emotion lives.
   Always open at 0 and close at 0.

5. **Set sharpness.** Usually one value held across the pattern, or a single gentle move. Treat it as
   colour — it will be approximated or ignored on most Android devices, so never let it carry the
   pattern's meaning.

6. **Check the duration budget.** Taps < 100 ms. Confirmations 150–400 ms. Notifications 200–500 ms.
   Celebrations 500–1500 ms. Ambient/ongoing 1–3 s. For a *positive reward* moment specifically, research
   puts the optimum near **400 ms** — both shorter and longer measurably reduce the effect.

7. **Validate, then feel it.** `python3 scripts/check_pattern.py my-pattern.json`, then test on a real
   iPhone and a real mid-range Android. There is no substitute for the second one.

## Worked example

*"A haptic for successfully sending money to someone."*

**Sentence:** "It's gone, and it went cleanly." Reassurance, not celebration — money leaving an account
shouldn't feel like winning a prize.

**Beats:** Two. A firm departure, then a lighter landing. Not three (too ceremonial), not one (doesn't
say "completed", only "registered").

**Timing:** 160 ms apart — clearly two beats, comfortably above Android's floor, total under the ~400 ms
reward window.

**Arc:** First beat stronger than the second (0.85 → 0.55). Falling, so it resolves rather than
escalates. Envelope mirrors the discrete events per the house convention.

**Sharpness:** 0.55 — mid. Crisp enough to feel deliberate and trustworthy, not so sharp it feels like an
alert.

```ts
export const transferSent: Pattern = {
  discretePattern: [
    { time: 0,   amplitude: 0.85, frequency: 0.55 },
    { time: 160, amplitude: 0.55, frequency: 0.5  },
  ],
  continuousPattern: {
    amplitude: [
      { time: 0,   value: 0    },
      { time: 6,   value: 0.85 },
      { time: 90,  value: 0    },
      { time: 160, value: 0.55 },
      { time: 260, value: 0    },
    ],
    frequency: [
      { time: 0,   value: 0.55 },
      { time: 260, value: 0.5  },
    ],
  },
};
```

260 ms total, two legible beats, falling arc, portable across platforms. Before writing anything custom
though — check whether `dewdrop` (210 ms, "a quiet confirmation of success") already says it. It very
nearly does, and a shipped preset you didn't have to tune is worth more than a bespoke one you did.

## Designing for Android without ruining iOS

iOS has one actuator across every iPhone and a genuine composition API. Android has whatever the
manufacturer chose, on a capability ladder that moves with the API level. Three rules follow.

**Carry meaning in amplitude and timing.** These are portable. Frequency is only truly honoured on iOS
and on Android API 36+ (`ADVANCED_SUPPORT`); below that Pulsar approximates it with composition
primitives or tick spacing. A pattern that distinguishes two states purely by sharpness is two identical
buzzes on most Android phones. `check_pattern.py` warns when a pattern's variance is concentrated in
frequency.

**Respect the 50 ms grid where beats must be countable.** iOS resolves ~5 ms, Android ~10× coarser.
A rapid triple that's crisp on an iPhone can smear into one long pulse on a mid-range Android.

**Android fails silently, not gracefully.** An unsupported composition plays *nothing*. Gate anything
elaborate on the detected support level:

```ts
const support = Settings.getHapticsSupportLevel();
if (support >= HapticSupport.STANDARD_SUPPORT) {
  composer.play();                  // the designed pattern
} else if (support > HapticSupport.NO_SUPPORT) {
  Presets.System.impactMedium();    // coarse but guaranteed
}
```

When the *right feel* genuinely differs per platform, `useAdaptiveHaptics` takes an
`{ ios, android }` config where each side is either a preset function or a full `Pattern`. Use it
deliberately — two divergent implementations is two things to maintain, and a single well-designed
portable pattern is usually better than a pair of mediocre platform-specific ones.

## Realtime patterns

When feedback should track a live value rather than play a fixed shape, `useRealtimeComposer` replaces
the pattern entirely. Map the gesture to amplitude and keep frequency roughly constant:

```tsx
const rt = useRealtimeComposer();

const pan = Gesture.Pan()
  .onUpdate((e) => {
    const progress = Math.min(Math.abs(e.translationY) / THRESHOLD, 1);
    rt.set(progress * 0.8, 0.4);           // first call starts it; tension builds with the pull
  })
  .onFinalize(() => rt.stop());            // end *and* cancel — never leave it running
```

Two things this is uniquely good at:

- **Tension arcs** — pull-to-refresh, drag-to-delete, charge-up. The build *is* the feedback, and a fixed
  pattern can't follow a gesture the user controls.
- **Detents** — `rt.playDiscrete(amp, freq)` when a value crosses a tick, snap point, or threshold. Fire
  on the *crossing*, not on every frame, or you'll produce a continuous buzz and drain the battery.

Design the amplitude curve, not just the mapping. A linear `progress → amplitude` map feels dead; an
eased one (`progress ** 2`, or flat until 60 % then rising) reads as tension approaching a threshold.
Cap the ceiling below 1.0 for anything held for more than a second — sustained full amplitude is fatiguing.

In `react-native-pulsar@1.7.0`, `set()` starts the haptic itself. In 1.6.1 only, you had to call
`rt.start()` first (or pass `true` as a third argument to `set()`); that API was reverted. Check the
installed version before writing this code — `references/api.md` has the full comparison.

## Numbers worth knowing

Measured across the 151 shipped core presets, useful as sanity bounds:

| | |
|---|---|
| Amplitude envelopes opening at value 0 | 101 of 101 |
| Amplitude envelopes closing at value 0 | 106 of 106 |
| Typical attack time (0 → first peak) | 5–8 ms (median 8) |
| Median gap between discrete events | 98 ms; minimum used 15 ms |
| Discrete gaps under 50 ms | 53 of 389 (~14%), always inside textural clusters |
| Median discrete event count | 3 (maximum 15) |
| Median amplitude envelope points | 7 (maximum 19) |
| Median frequency envelope points | 3 (maximum 12) — frequency is nearly always near-static |
| Duration range | 0 ms (single impulse) to 3200 ms (`breath`) |

The frequency row is the one to internalize: the library that designed these patterns barely modulates
sharpness. Neither should you.
