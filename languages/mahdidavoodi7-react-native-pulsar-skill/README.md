# react-native-pulsar-skill

**React Native haptics for Claude Code: an agent skill for designing and implementing haptic feedback
with `react-native-pulsar`, on iOS, Android and Expo.**

[![MIT license](https://img.shields.io/badge/license-MIT-black.svg)](LICENSE)
[![react-native-pulsar 1.7.0](https://img.shields.io/badge/react--native--pulsar-1.7.0-black.svg)](https://www.npmjs.com/package/react-native-pulsar)
[![Claude Code skill](https://img.shields.io/badge/Claude_Code-skill-black.svg)](https://code.claude.com/docs/en/skills)
[![Python 3, no deps](https://img.shields.io/badge/python-3%2C%20no%20deps-black.svg)](scripts/)

An [agent skill](https://agentskills.io) that teaches [Claude Code](https://code.claude.com/docs/en/skills)
(and any other tool that reads `SKILL.md` agent skills) how to design and implement haptic feedback in
React Native with [Pulsar](https://github.com/software-mansion/pulsar)
([`react-native-pulsar`](https://www.npmjs.com/package/react-native-pulsar)), Software Mansion's
open-source haptics library. It works in bare React Native and Expo projects alike.

It covers the two halves of the job that are easy to get wrong:

- **The API** — verified against the published npm package (`react-native-pulsar@1.7.0`), not the docs
  site, because several official examples don't work (`Presets.Success` doesn't exist; the realtime
  composer's API changed between 1.6.1 and 1.7.0; the Expo install tab omits a hard peer dependency).
- **The design** — which of the 151 presets fits a given UI moment, when a custom pattern is justified,
  how to compose one that carries meaning instead of buzzing, and what survives the trip from an iPhone
  to a mid-range Android.

Once installed it loads itself whenever a request mentions haptics, vibration, Pulsar, a preset, or
just asks for an interaction to feel "more physical", "satisfying" or "premium" — see
[How to use](#how-to-use) for what that looks like in practice.

## What's inside

```
SKILL.md                     the skill itself — mechanism choice, preset lookup, code, traps, verification
references/
  api.md                     complete verified API surface, install, Settings, enums, Jest, version differences
  pattern-design.md          envelope archetypes, annotated shipped patterns, the physics, a worked example
  presets.md                 all 151 core presets grouped by use case + system presets + tag taxonomy
scripts/
  find_preset.py             search the preset catalog by keyword and/or tag axis; dump any preset's pattern
  check_pattern.py           validate a custom Pattern and draw its amplitude envelope as ASCII
assets/
  presets.json               machine-readable records for all 206 RN-available presets, with full patterns
evals/                       prompts + expected outputs for checking the skill still behaves after edits
install.sh                   copies (or symlinks) the skill into ~/.claude/skills or a project's .claude/skills
```

The two scripts are plain Python 3 with no dependencies and are useful on their own — see below.

## Install

**User scope** (available in every project on this machine):

```bash
git clone https://github.com/mahdidavoodi7/react-native-pulsar-skill.git
cd react-native-pulsar-skill && ./install.sh
```

**Project scope** (commit it and the whole team gets it):

```bash
./install.sh /path/to/your-react-native-app
# → /path/to/your-react-native-app/.claude/skills/react-native-pulsar
```

**Manual**: copy `SKILL.md`, `references/`, `scripts/` and `assets/` into a `react-native-pulsar/` folder
under `~/.claude/skills/` or `<project>/.claude/skills/`. That's all the installer does.

Then start a new Claude Code session (or reload the VS Code window). You can also invoke it explicitly
with `/react-native-pulsar`. The scripts need `python3` on `PATH`; the rest of the skill works without it.

`./install.sh --link` symlinks this checkout instead of copying, which is convenient while editing the skill.

## How to use

You don't call the skill; you describe the interaction. Claude picks it up from context (or invoke it
explicitly with `/react-native-pulsar` to be sure) and follows its procedure: choose the mechanism, search
the catalog instead of guessing preset names, write 1.7.0-correct code, and say what still needs a real
device.

### Pick presets for a screen

> add haptics to the workout screen — start button, pause, "complete set", and something when the rest
> timer hits zero. we already use react-native-pulsar

Claude searches the catalog and comes back with one preset per moment, weighted to the stakes of each,
and wires them up as plain synchronous calls:

```tsx
import { Presets } from 'react-native-pulsar';

<Pressable onPress={() => { Presets.strike(); startWorkout(); }}>   // primary CTA: confident
<Pressable onPress={() => { Presets.push();   pause(); }}>          // secondary: quieter
<Pressable onPress={() => { Presets.dewdrop(); completeSet(); }}>   // quiet success, no fanfare
// rest timer hits zero → Presets.chime()  (warm, friendly, 380 ms — not an alarm)
```

It will also flag when the codebase already uses a different preset for the same meaning, because one
meaning → one haptic is the rule it enforces.

### Add haptics to an existing component, Android included

> here's my checkout button. add pulsar haptics for success and failure — it has to actually work on
> cheap android phones

Instead of a comment promising Android support, you get capability detection with a real fallback:

```tsx
import { Presets, Settings, HapticSupport } from 'react-native-pulsar';

const support = Settings.getHapticsSupportLevel();          // JS thread, not a worklet

function paymentSucceeded() {
  if (support >= HapticSupport.STANDARD_SUPPORT) Presets.coinDrop();
  else if (support > HapticSupport.NO_SUPPORT)   Presets.System.notificationSuccess();
}

function paymentFailed() {
  if (support >= HapticSupport.STANDARD_SUPPORT) Presets.buzz();
  else if (support > HapticSupport.NO_SUPPORT)   Presets.System.notificationError();
}
```

…plus a note that `Settings.forceHapticsSupportLevel()` lets you test the fallback branch on a flagship
phone.

### Compose a custom, signature pattern

> we need a haptic for the "it's a match" moment. exciting but not obnoxious — a heartbeat that speeds
> up and then resolves. nothing in the presets feels right

Claude writes the sentence the haptic is saying, counts the beats, places them with Android-safe gaps,
draws the amplitude arc, and runs the result through `check_pattern.py` before showing it:

```ts
// Hoisted to module scope: usePatternComposer re-parses natively when the reference changes.
export const itsAMatch: Pattern = {
  discretePattern: [
    { time: 0,   amplitude: 0.55, frequency: 0.35 },   // lub
    { time: 120, amplitude: 0.45, frequency: 0.3  },   // dub
    { time: 420, amplitude: 0.7,  frequency: 0.4  },   // lub — closer
    { time: 510, amplitude: 0.6,  frequency: 0.35 },   // dub
    { time: 760, amplitude: 1,    frequency: 0.6  },   // resolution: one clean beat
  ],
  continuousPattern: {
    amplitude: [
      { time: 0, value: 0 }, { time: 8, value: 0.55 }, { time: 110, value: 0.05 },
      { time: 120, value: 0.45 }, { time: 220, value: 0 },
      { time: 420, value: 0.7 }, { time: 500, value: 0.05 },
      { time: 510, value: 0.6 }, { time: 620, value: 0 },
      { time: 760, value: 1 }, { time: 900, value: 0 },
    ],
    frequency: [{ time: 0, value: 0.35 }, { time: 900, value: 0.5 }],
  },
};

function MatchScreen() {
  const { play } = usePatternComposer(itsAMatch);
  useEffect(() => { play(); }, [play]);
}
```

You also get the reasoning — why two heartbeats and not three, why the gap tightens, why the meaning is
carried in amplitude and timing rather than sharpness (most Android phones can't render sharpness).

### Gesture-driven, realtime haptics

> make pull-to-refresh feel like it's building tension as you pull

```tsx
const rt = useRealtimeComposer();

const pan = Gesture.Pan()
  .onUpdate((e) => {
    const progress = Math.min(e.translationY / THRESHOLD, 1);
    rt.set(progress * progress * 0.8, 0.4);   // eased — linear feels dead; first call starts it
  })
  .onFinalize(() => rt.stop());               // fires on cancel too, so it can't get stuck on
```

If your `package.json` is on `1.6.x`, the skill notices and either recommends the upgrade or writes the
`rt.start()`-first form that version needs, instead of silently assuming one API.

### Just ask questions

> which pulsar preset for a destructive delete?
> can I loop a preset?
> why does my haptic make a sound in the simulator?

`cleave()` (250 ms, "high-stakes, no undo"); no — there's no loop API, build the repeats into the timeline
or use a timer; because Pulsar synthesizes audio from the pattern in debug builds — `Settings.enableSound(false)`.

## Using the scripts directly

Search the catalog in use-case language. Every preset is tagged on four axes — Intensity, Sharpness,
Shape, Duration — so a described feeling translates into filters:

```bash
$ python3 scripts/find_preset.py "payment"
1 core preset(s) matched; showing 1:

  Presets.coinDrop()                           675ms  Bold/Rigid/Saw/Extended
      A playful cascade of coins, ideal for reward moments, payment confirmations, or in-app purchases.

$ python3 scripts/find_preset.py error --intensity Bold --duration Short
$ python3 scripts/find_preset.py --intensity Gentle --shape Peak --max-ms 100
$ python3 scripts/find_preset.py --system                # OS-native presets (impactMedium, Android.*)
$ python3 scripts/find_preset.py --axes                  # the taxonomy, with guidance per tag
$ python3 scripts/find_preset.py --show Coil             # full record + pattern JSON, ready to bend
```

Validate a custom pattern before it goes anywhere near a device. It accepts JSON or a TypeScript object
literal, and exits non-zero on errors:

```bash
$ cat MyPattern.ts | python3 scripts/check_pattern.py --stdin
Amplitude envelope:
  1.0 |                                                          **
      |                                                          | |
      |                                         ***************  |  *
      |                *************************               * |   *
  0.0 |***                                                      *     *
       +----------------------------------------------------------------
        0ms                                                    650ms

note    2 discrete event(s), 8 amplitude point(s), 4 frequency point(s), 650ms total.
OK — pattern is structurally valid and within normal design bounds.
```

It catches the mistakes that fail silently at runtime — `amplitude: 90` instead of `0.9`, timestamps that
go backwards, envelopes that don't open and close at zero, pulses too close together for Android's ~50 ms
timing grid, and patterns whose meaning lives only in `frequency` (which most Android devices can't render).

## Relationship to the official skill

Software Mansion publishes their own `pulsar-haptics` skill in
[software-mansion-labs/skills](https://github.com/software-mansion-labs/skills), covering every Pulsar
package (iOS, Android, KMP, Flutter, Web, React Native) with a workflow focused on inspecting your code
and matching the installed version.

This one is narrower and more opinionated: React Native only, with a searchable preset catalog, a pattern
validator, a curated "workhorse presets" table, and a chapter on how to design a pattern that says
something. Use whichever fits — or both: this one installs as `react-native-pulsar`, theirs as
`pulsar-haptics`, so they sit side by side without clashing.

## Accuracy and versions

Everything in `references/api.md` was checked against the published tarball, and the numbers in
`pattern-design.md` (attack times, gap medians, envelope conventions) are measured across the shipped
preset data. The skill states which version it was verified against and calls out the one breaking change
so far:

| | 1.6.1 | 1.7.0 |
|---|---|---|
| `useRealtimeComposer().start()` | required before `set()` | removed — `set()` auto-starts |
| `react-native-pulsar/jest-mock` | missing | shipped |
| iOS foreground guard | none | haptics only play while the app is active |

If a new `react-native-pulsar` release changes the API or adds presets, the places to update are
`references/api.md`, the version note in `SKILL.md`, and `assets/presets.json` (which drives both scripts
and the catalog in `references/presets.md`). `evals/evals.json` has prompts to sanity-check the result.

## Who made this

Built and maintained by [Mehdi](https://github.com/mahdidavoodi7)
([@mehdi_made](https://x.com/mehdi_made) on X), the developer behind
[Motionary](https://motionary.dev), a library of premium, production-ready React Native animations
and interactions hand-crafted with Reanimated, Skia, Gesture Handler and Expo. Haptics are the half of
"feel" a screen recording can't show; this skill grew out of wiring them into Motionary's drops and
getting the same moments to land on Android.

If you're here for the visual half of the same problem:

- [React Native animations](https://motionary.dev/animations): the drops, copy-paste animation
  components with the interaction already tuned
- [Builds](https://motionary.dev/builds): real React Native apps shipped end to end, with the drops inside
- [Free React Native components](https://motionary.dev/components): a copy-paste reference set
- [The Motionary blog](https://motionary.dev/blog), including
  [the best React Native UI libraries in 2026](https://motionary.dev/blog/best-react-native-ui-libraries-2026)
  and [why shape beats shimmer in skeleton loading](https://motionary.dev/blog/react-native-skeleton-loading)

## Contributing

Issues and PRs welcome — especially corrections where the package has moved on, and better preset
recommendations for moments the workhorse table doesn't cover. If you change `SKILL.md` or the
references, run the prompts in `evals/` against the installed skill and confirm every preset name it
produces resolves with `find_preset.py --show <name>`.

## License

[MIT](LICENSE). Pulsar itself is MIT-licensed by Software Mansion; this project is not affiliated with them.
