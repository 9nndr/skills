# Motion analysis — reference

## Measuring the reference video

```bash
# Duration, fps, resolution
ffprobe -v error -select_streams v:0 \
  -show_entries stream=r_frame_rate,width,height \
  -show_entries format=duration -of default=nw=1 ref.mp4

# Frames at a known rate — 60fps ⇒ frame N is at N × 16.667ms
mkdir -p build/motion/ref
ffmpeg -v error -i ref.mp4 -vf fps=60 build/motion/ref/%04d.png

# Just the segment that matters
ffmpeg -v error -ss 00:00:02.1 -to 00:00:02.6 -i ref.mp4 -vf fps=60 build/motion/ref/%04d.png

# Contact sheet — the whole motion on one image, easy to read at a glance
ffmpeg -v error -i ref.mp4 -vf "fps=20,scale=240:-1,tile=6x4" build/motion/ref_sheet.png
```

## Reading easing off the frames

Track one edge (a sheet's top, a chip's left) across frames and note the per-frame delta:

| Delta pattern over time | Curve |
|---|---|
| Constant | `Curves.linear` — rare in good design, usually a progress indicator |
| Large → small | **ease-out** (`easeOut`, `easeOutCubic`, `fastOutSlowIn`) — the default for entrances |
| Small → large | **ease-in** — exits, things leaving the screen |
| Small → large → small | **ease-in-out** — moves between two on-screen positions |
| Passes the target, comes back | **spring / overshoot** — `easeOutBack` or a `SpringSimulation`, never a plain cubic |
| Overshoots several times, decaying | Underdamped spring — must be a `SpringSimulation` |

Material's standard easing is `Curves.fastOutSlowIn`. iOS-native motion usually reads closer to
`Curves.easeInOut` with a spring on interactive elements.

## Frame budget

At 60fps a frame is **16.67 ms**; at 120fps, **8.33 ms**.

| Duration | Frames @60 | Reads as |
|---|---|---|
| 100 ms | 6 | Instant — state changes, ripples |
| 200 ms | 12 | Quick — small elements, chips, toggles |
| 300 ms | 18 | Standard — most component transitions |
| 400–500 ms | 24–30 | Deliberate — sheets, full-screen transitions |
| >600 ms | 36+ | Slow. Justify it, or the app feels sluggish |

If your measured duration lands far outside these, re-measure before you re-implement.

## Choosing the mechanism

| Reference shows | Use |
|---|---|
| One property, fires on state change | `AnimatedContainer` / `AnimatedOpacity` / `AnimatedAlign` |
| One property, custom control | `TweenAnimationBuilder` |
| Several properties, overlapping phases | One `AnimationController` + `Interval` per phase |
| Content swap | `AnimatedSwitcher` (set a `Key` or it won't animate) |
| List insert/remove | `AnimatedList` / `SliverAnimatedList` |
| Element persists across routes | `Hero`, or a custom `PageRouteBuilder` |
| Gesture-driven, interruptible | Controller driven by the gesture + `animateWith(SpringSimulation)` |
| Overshoot / bounce | `SpringSimulation`, or `Curves.easeOutBack` for a mild one |
| Staggered entrance | One controller, `Interval(i*stagger, i*stagger + dur)` per child |
| Illustrated / vector motion | Lottie or Rive — **ask before adding the dependency** |

### Phased motion on one controller

```dart
late final _c = AnimationController(vsync: this, duration: const Duration(milliseconds: 420));

// Windows are fractions of the total duration — 80ms/420ms = 0.19
late final _scrim = CurvedAnimation(parent: _c, curve: const Interval(0.00, 0.29, curve: Curves.easeOut));
late final _sheet = CurvedAnimation(parent: _c, curve: const Interval(0.19, 0.86, curve: Curves.easeOutCubic));
late final _body  = CurvedAnimation(parent: _c, curve: const Interval(0.71, 1.00, curve: Curves.easeIn));

@override
void dispose() {
  _c.dispose();   // not optional
  super.dispose();
}
```

One controller for the whole motion keeps the phases locked together and makes reversal correct for
free. Several controllers drift apart the moment the animation is interrupted.

### Interruptible gesture motion

```dart
void _onDragEnd(DragEndDetails d) {
  final velocity = d.primaryVelocity ?? 0;
  final sim = SpringSimulation(
    const SpringDescription(mass: 1, stiffness: 500, damping: 30),
    _c.value,
    velocity.abs() > 700 ? (velocity < 0 ? 1.0 : 0.0) : (_c.value > 0.5 ? 1.0 : 0.0),
    -velocity / _sheetHeight,
  );
  _c.animateWith(sim);   // continues from the current position — never jumps
}
```

The test for interruptibility: grab the element mid-animation. If it jumps, the animation is
position-driven instead of continuing from its current value.

## Reduced motion

```dart
final reduce = MediaQuery.disableAnimationsOf(context);
// Provide a real alternative — cross-fade or an instant change — not just a shorter duration.
```

Reduced motion is a health accommodation. Verify it: `setPermissions`/device settings in the Maestro
run, and a Widgetbook scenario with animations disabled.

## Comparing actual vs reference

```bash
# Extract both at the same rate
ffmpeg -v error -i build/motion/actual.mp4 -vf fps=60 build/motion/act/%04d.png

# Stack them for a side-by-side clip
ffmpeg -v error -i ref.mp4 -i build/motion/actual.mp4 \
  -filter_complex "[0:v]scale=360:-1[a];[1:v]scale=360:-1[b];[a][b]hstack" \
  build/motion/compare.mp4

# Contact sheets at matched timestamps, for the phase boundaries
ffmpeg -v error -i ref.mp4            -vf "fps=20,scale=240:-1,tile=6x4" build/motion/ref_sheet.png
ffmpeg -v error -i build/motion/actual.mp4 -vf "fps=20,scale=240:-1,tile=6x4" build/motion/act_sheet.png
```

Send `compare.mp4` and both contact sheets to the user each iteration. Comparing two videos from
memory is not comparison.

## Measuring frame cost

```bash
flutter run --profile
```

DevTools → Performance → frame chart. Any frame over 16.7 ms during the transition is jank the user
can see. `debugProfileBuildsEnabled = true` shows which widgets rebuild per frame — an animation that
rebuilds a large subtree every frame needs `AnimatedBuilder` with a `child:` passed through, so the
static part is built once.
