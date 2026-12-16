# react-native-pulsar API reference

Verified against the published npm tarball `react-native-pulsar@1.7.0` (August 2026) — not just the docs
site, because several docs examples are wrong; see [Known bugs](#known-bugs-in-the-official-docs). Where
1.6.1 differs it is called out; see [Version differences](#version-differences). MIT licensed.

## Contents

- [Install and requirements](#install-and-requirements)
- [Complete export surface](#complete-export-surface)
- [Presets](#presets)
- [usePatternComposer](#usepatterncomposer)
- [useRealtimeComposer](#userealtimecomposer)
- [useAdaptiveHaptics](#useadaptivehaptics)
- [Settings](#settings)
- [Enums](#enums)
- [Caching and preloading](#caching-and-preloading)
- [Simulator audio](#simulator-audio)
- [Testing](#testing)
- [Version differences](#version-differences)
- [Known bugs in the official docs](#known-bugs-in-the-official-docs)
- [What does not exist](#what-does-not-exist)

## Install and requirements

```bash
npx expo install react-native-pulsar react-native-worklets
npx expo prebuild
```

or `npm install react-native-pulsar react-native-worklets` in a bare project, then `pod install`.

- **New Architecture required.** It's a TurboModule (`TurboModuleRegistry.getEnforcing('RNPulsar')`),
  which means it **throws at import time** if the native side isn't linked — a missing pod install
  surfaces as a crash on first import, not a silent no-op.
- **`react-native-worklets` is a hard peer dependency**, not optional. `useSharableState` imports
  `createSynchronizable` from it. The docs' Expo tab omits it; the READMEs include it. Install it.
- Docs claim React Native 0.71+, but `react-native-worklets` realistically requires a much newer RN.
- **No Expo config plugin exists** — installation is plain autolinking. **Expo Go will not work**; you
  need a development build or bare workflow.
- iOS: Core Haptics + AVFoundation + UIKit, via the `PulsarHaptics` CocoaPod (renamed from
  `Pulsar-haptics` so it builds under `use_frameworks!`). Standalone iOS SDK targets iOS 13+/Swift 5.9+.
  No permissions or Info.plist keys needed.
- iOS, 1.7.0: **haptics only play while the app is active.** `Pulsar_play`, `PatternComposer_play`,
  `RealtimeComposer_set` and `RealtimeComposer_playDiscrete` all return early unless
  `UIApplication.applicationState == .active`. Native exceptions are caught and logged as
  `[RNPulsar] Ignored <method> after native exception: …` instead of crashing.
- Android: `minSdk 24`. **The `VIBRATE` permission is already declared in the library's own manifest** and
  merged into your app — nothing to add. (Only the standalone Kotlin SDK requires you to declare it.)
- `react-native-gesture-handler` appears in nearly every example but is *not* a dependency.

## Complete export surface

```ts
export { Presets, Settings, useRealtimeComposer, usePatternComposer, useAdaptiveHaptics };
export type { Pattern, PatternComposer, AdaptivePreset, AdaptivePresetConfig,
              AdaptiveHaptics, RealtimeComposer };
export { HapticSupport, RealtimeComposerStrategy };   // runtime numeric enums
```

That is the entire public API. Everything is **synchronous** — no Promises, no callbacks, no event
emitter. There is no initialization step; the native engine is created lazily on first use.

## Presets

A plain nested object of zero-arg functions, not a class or enum. Every leaf is `'worklet'`-annotated, so
it can be called directly from Reanimated worklets and Gesture Handler callbacks on the UI thread.

```ts
import { Presets } from 'react-native-pulsar';

Presets.hammer();                             // one of 151 core presets
Presets.System.impactMedium();                // one of 9 cross-platform system presets
Presets.System.Android.primitiveLowTick();    // one of 37 Android-only system presets
```

Signature of every preset: `() => void`.

Internally each maps to a PascalCase string: `Presets.dogBark()` → `Pulsar_play('DogBark')`. That
mapping matters only for `Settings.preloadPresets`, which takes the **PascalCase** names.

There is no `getByName()` in React Native (it exists in the iOS/Android/KMP SDKs), and no way to stop an
individual preset — only `Settings.stopHaptics()`, which stops everything.

## usePatternComposer

```ts
function usePatternComposer(pattern?: Pattern): {
  play: () => void;       // worklet-safe
  stop: () => void;       // worklet-safe
  parse: (pattern: Pattern) => void;   // NOT worklet-safe
  isParsed: () => boolean;             // NOT worklet-safe
};
```

```ts
const pattern: Pattern = { /* ... */ };   // hoist to module scope

function MyComponent() {
  const composer = usePatternComposer(pattern);
  const tap = Gesture.Tap().onEnd(() => composer.play());
  return <GestureDetector gesture={tap}>{/* ... */}</GestureDetector>;
}
```

Behaviour worth knowing, read off the implementation:

- The pattern is parsed natively in a `useEffect` and **re-parsed whenever it changes by reference**. An
  inline object literal therefore re-parses on every render. Hoist it or `useMemo` it.
- Native resources are released on unmount.
- Calling `parse()` repeatedly replaces the id without releasing the previous one until unmount — avoid
  parsing in a loop.
- The docs claim all hook methods are worklet-compatible. `play` and `stop` are; `parse` and `isParsed`
  are not.

## useRealtimeComposer

```ts
function useRealtimeComposer(): {
  set: (amplitude: number, frequency: number) => void;
  playDiscrete: (amplitude: number, frequency: number) => void;
  stop: () => void;
  isActive: () => boolean;
};
```

All four methods are genuinely worklet-safe. Takes no parameters. Stops automatically on unmount.

**`set()` auto-starts.** On iOS the native composer checks `isPlaying`, starts the Core Haptics realtime
player if needed, then sends the new intensity/sharpness as dynamic parameters. Every later `set()` just
updates. `stop()` ends the continuous haptic; `isActive()` reflects whether one is running. There is no
`start()` in 1.7.0 — 1.6.1 briefly had one; see [Version differences](#version-differences).

```tsx
const rt = useRealtimeComposer();

const pan = Gesture.Pan()
  .onUpdate((e) => rt.set(Math.min(Math.abs(e.translationY) / 200, 1), 0.5))
  .onFinalize(() => rt.stop());   // fires on cancel too, unlike onEnd
```

`playDiscrete(amp, freq)` plays one transient event through its own player and does not touch the
continuous one — so it works with or without an active `set()`.

Values are clamped to 0–1 on iOS; on Android they "should be" in range. `set()` is a no-op while
`Settings.enableHaptics(false)` is in effect.

Note there is **one shared native realtime composer** — the underlying TurboModule methods take no
instance id, so multiple `useRealtimeComposer()` hooks in a tree all drive the same native object.

## useAdaptiveHaptics

```ts
type AdaptivePresetConfig = (() => void) | Pattern;
type AdaptivePreset = { ios: AdaptivePresetConfig; android: AdaptivePresetConfig };

function useAdaptiveHaptics(preset: AdaptivePreset): { play: () => void };
```

```ts
const adaptive = {
  ios: Presets.System.notificationSuccess,   // a preset function reference, not a call
  android: {
    discretePattern: [
      { time: 0, amplitude: 1, frequency: 0.5 },
      { time: 150, amplitude: 0.6, frequency: 0.4 },
    ],
    continuousPattern: { amplitude: [], frequency: [] },
  },
};

const haptics = useAdaptiveHaptics(adaptive);
```

The branch is `Platform.OS === 'ios' ? preset.ios : preset.android`, so **anything that isn't iOS —
including web — takes the android branch**.

Note the failure mode: if the config value isn't a function it's treated as a `Pattern`. So a typo'd
preset name resolves to `undefined`, falls to the pattern branch, and calls `play()` on an unparsed
composer — a silent no-op. This is exactly how the official docs example is broken.

## Settings

Plain object of functions. **None of them are worklet-safe** — call from the JS thread.

```ts
Settings.enableHaptics(state: boolean): void
Settings.enableSound(state: boolean): void
Settings.enableCache(state: boolean): void
Settings.clearCache(): void
Settings.preloadPresets(names: string[]): void        // PascalCase: ['Fanfare', 'Explosion']
Settings.stopHaptics(): void
Settings.shutDownEngine(): void
Settings.getHapticsSupportLevel(): HapticSupport
Settings.forceHapticsSupportLevel(level: HapticSupport): void          // Android only
Settings.enableImpulseCompositionMode(state: boolean): void            // Android only
Settings.setRealtimeComposerStrategy(strategy: RealtimeComposerStrategy): void  // Android only
```

`enableHaptics(false)` is the hook for a user-facing "haptic feedback" app setting. Note that Pulsar has
**no API to query the OS-level haptics setting** — `isHapticsEnabled` exists on the standalone iOS SDK
but reflects Pulsar's own flag and isn't bridged to React Native.

## Enums

```ts
enum HapticSupport {
  NO_SUPPORT = 0,
  LIMITED_SUPPORT = 1,    // timing-based waveform only (API 26+)
  STANDARD_SUPPORT = 2,   // amplitude + timing control
  ADVANCED_SUPPORT = 3,   // envelope + frequency profile (API 36+)
}
```

Ordered numeric, so `>=` comparison is the intended usage:

```ts
if (Settings.getHapticsSupportLevel() >= HapticSupport.STANDARD_SUPPORT) { /* ... */ }
```

**Frequency is only truly honoured at `ADVANCED_SUPPORT`.** Below that Pulsar approximates it. Design
accordingly.

`forceHapticsSupportLevel(level)` (Android) forces a lower level on a capable device so you can test
fallback paths. Pass the exported enum, not a local alias.

```ts
enum RealtimeComposerStrategy {
  ENVELOPE = 0,                            // Envelope API, API 36+. Can oscillate/be unstable.
  PRIMITIVE_TICK = 1,                      // TICK primitives at varying intervals. Discrete, not smooth.
  PRIMITIVE_COMPLEX = 2,                   // Multiple primitives depending on requested frequency.
  ENVELOPE_WITH_DISCRETE_PRIMITIVES = 3,   // DEFAULT. Envelope for continuous + primitives for discrete.
}
```

Android only. The default hybrid is right for most apps; switch to `PRIMITIVE_TICK` or
`PRIMITIVE_COMPLEX` if realtime haptics feel unstable on target hardware.

## Caching and preloading

Caching is **on by default**: the first `play` of a preset builds a native player and reuses it. Preloading
is **opt-in** and moves that cost to a moment you choose.

```ts
Settings.preloadPresets(['Strike', 'Snap', 'Buzz']);
```

Preloading implicitly enables caching, and preloaded presets stay resident until `clearCache()`. Worth it
for presets on a hot path — a button that fires on every tap, a game's core loop, a known onboarding
sequence — where first-play latency would be perceptible.

## Simulator audio

Simulators have no haptic hardware, so Pulsar synthesizes **audio** from the pattern's amplitude,
frequency and duration and plays that instead. It works for both built-in presets and custom patterns, so
you can hear the shape of a haptic you just wrote.

**Sound is on by default in debug builds.** Disable with `Settings.enableSound(false)`. This is why
haptics may seem to make noise during development — it's intentional.

It's a genuine aid for iterating on pattern *shape*, but it tells you nothing about how a pattern feels
in the hand. It doesn't replace device testing.

## Testing

1.7.0 ships a Jest mock at `react-native-pulsar/jest-mock` (`jest-mock.js` is in the package's `files`
and `exports`):

```ts
jest.mock('react-native-pulsar', () => require('react-native-pulsar/jest-mock'));
```

What it gives you: `Presets` is a deep Proxy where every leaf at any depth
(`Presets.System.Android.effectClick`) is a stable `jest.fn()`, so `expect(Presets.strike).toHaveBeenCalled()`
works. `Settings.*` are all `jest.fn()`, with `getHapticsSupportLevel` returning `ADVANCED_SUPPORT` (3).
The three hooks are `jest.fn()`s returning objects of `jest.fn()`s (`isParsed`/`isActive` return `false`).
Both enums are exported with real values. Override with `(Settings.getHapticsSupportLevel as
jest.Mock).mockReturnValue(HapticSupport.LIMITED_SUPPORT)` to test fallback branches.

Mocking is required, not merely convenient: `TurboModuleRegistry.getEnforcing` throws in a Jest
environment because there's no native module to bind to.

On **1.6.1 the file doesn't exist** — `require('react-native-pulsar/jest-mock')` fails. Inline equivalent:

```ts
jest.mock('react-native-pulsar', () => ({
  Presets: new Proxy({}, { get: () => jest.fn() }),
  Settings: { enableHaptics: jest.fn(), getHapticsSupportLevel: jest.fn(() => 3) },
  usePatternComposer: () => ({ play: jest.fn(), stop: jest.fn(),
                               parse: jest.fn(), isParsed: () => false }),
  useRealtimeComposer: () => ({ start: jest.fn(), set: jest.fn(),
                                playDiscrete: jest.fn(), stop: jest.fn(), isActive: () => false }),
  useAdaptiveHaptics: () => ({ play: jest.fn() }),
  HapticSupport: { NO_SUPPORT: 0, LIMITED_SUPPORT: 1, STANDARD_SUPPORT: 2, ADVANCED_SUPPORT: 3 },
}));
```

## Version differences

| | 1.6.1 (2 Jun 2026) | 1.7.0 (11 Aug 2026) |
|---|---|---|
| `useRealtimeComposer().start()` | exists; required before `set()` | **removed** |
| `set(amp, freq, startIfNeeded?)` | third arg opts into auto-start | `set(amp, freq)` — always auto-starts |
| `react-native-pulsar/jest-mock` | not published | shipped |
| iOS foreground guard | none | plays only while app is active |
| iOS pod name | `Pulsar-haptics` | `PulsarHaptics` |

The `start()` API was added in PR #46 and reverted in PR #107 ("restore auto-starting set()"), so it lived
in exactly one release. Code written for either version fails silently on the other: 1.6.1-style code on
1.7.0 throws `rt.start is not a function` (or, in a worklet, crashes the UI runtime); 1.7.0-style code on
1.6.1 never vibrates. Check `npm ls react-native-pulsar` before writing realtime code.

Landed on `main` after 1.7.0 and **not in any published release** as of August 2026: a `sound` field on
`Pattern` for synchronized audio + haptics, and loading `.pulsar` bundles with typed presets. Don't
reach for them until a release notes them.

## Known bugs in the official docs

- **`Presets.Success` does not exist.** It's used in the docs' own `useAdaptiveHaptics` example (still
  there as of August 2026). There is no `Success` or `success` key in `Presets`. It resolves to
  `undefined`, falls through `useAdaptiveHaptics`'s pattern branch, and silently plays nothing. Use
  `Presets.System.notificationSuccess`.
- **There is no `breathing()`.** Older docs listed it (152 presets); the shipped one is `breath()` and the
  presets playground now correctly lists 151.
- **The docs' Expo install tab omits `react-native-worklets`.** It's a hard peer dependency; the package
  README includes it. Install it.
- **The docs claim React Native 0.71+**, but `react-native-worklets` realistically requires a much newer
  RN with the New Architecture.
- The docs describe the realtime composer's `set()` as updating "the ongoing haptic", which reads as if
  something must already be playing. It isn't — `set()` starts it.

## What does not exist

Confirmed absent from the published package — don't reach for these:

- `Pulsar.play()`, a default export, `useHaptics()`, `HapticPlayer`, any React component, any provider or
  context, any init step.
- `useRealtimeComposer().start()` (1.7.0) — see [Version differences](#version-differences).
- **Looping/repeat.** No `loop`, `repeat`, or `count` parameter anywhere. Repetition means building the
  repeats into the pattern timeline or re-invoking on a timer.
- **Global intensity scaling.** Only per-event `amplitude` and the boolean `Settings.enableHaptics`.
- Playback-finished callbacks or events.
- Playing a preset by string name from React Native.
- Any documented limit on pattern duration, event count, or minimum event spacing — the JS layer performs
  no validation or clamping and passes patterns straight to native. (Core Haptics and Android
  `VibrationEffect` have their own platform limits, which Pulsar does not document.)
- Behaviour of `Presets.System.Android.*` on iOS is undocumented; guard with `Platform.OS`.

## Sources

- React Native SDK reference: https://docs.swmansion.com/pulsar/sdk/react-native/
- SDK overview (patterns, caching, simulator audio): https://docs.swmansion.com/pulsar/sdk/overview/
- Android SDK (support levels, permissions): https://docs.swmansion.com/pulsar/sdk/android/
- Presets playground: https://docs.swmansion.com/pulsar/presets-playground/
- Repository: https://github.com/software-mansion/pulsar
- Published source (authoritative): https://unpkg.com/react-native-pulsar@1.7.0/src/
- Jest mock source: https://unpkg.com/react-native-pulsar@1.7.0/jest-mock.js
