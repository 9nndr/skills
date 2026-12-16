---
name: perf-audit
description: Diagnose and fix Flutter performance problems with measurements — jank, dropped frames, excessive rebuilds, slow scrolling, shader compilation stutter, memory growth, and startup time. Use when the app feels slow or janky, when a list scrolls poorly, when an animation stutters, or when asked to optimise Flutter UI.
allowed-tools: Bash, Read, Grep, Glob, Edit, Write
---

# perf-audit — a number before, a number after, or it didn't happen

Flutter performance work is unusually easy to fake: you add `const`, the code looks better, and
nobody measures whether anything changed. This skill's gate is a before/after number.

> **Measure in `--profile` mode.** Debug builds are unoptimised with assertions on. Every performance
> conclusion drawn from a debug build is unreliable in both directions.

## Process

### 1. Reproduce and measure the baseline

```bash
flutter run --profile -d <device>
```

DevTools → Performance. Record while doing the slow thing. Capture:

- **Frame times.** >16.7 ms (60 Hz) or >8.3 ms (120 Hz) is a dropped frame.
- **UI vs Raster split.** This tells you which half of the problem you have — and it is the single
  most important thing to establish before changing any code:
  - **UI thread slow** → your Dart is slow. Too many rebuilds, expensive `build`, work on the main
    isolate.
  - **Raster thread slow** → the GPU is slow. Opacity layers, clips, shadows, `saveLayer`, big images.

Record the actual numbers. "It feels janky" is not a baseline.

### 2. Diagnose by thread

**UI thread**
```dart
debugProfileBuildsEnabled = true;     // which widgets rebuild, per frame
debugPrintRebuildDirtyWidgets = true;
```
Common causes: `setState` too high in the tree · `Widget _buildX()` methods · missing `const` ·
watching a whole provider instead of a field · building a full list instead of `ListView.builder` ·
JSON parsing or crypto on the main isolate (move to `compute`/an isolate).

**Raster thread**
```
Performance overlay · "Highlight repaints" · "Highlight oversized images"
```
Common causes: `Opacity` where `AnimatedOpacity`/`FadeTransition` or a colour alpha would do ·
`ClipRRect` on a scrolling item (use a `BorderRadius` decoration) · large `BackdropFilter` ·
shadows on many items · full-resolution images in thumbnails (`cacheWidth`/`cacheHeight`) ·
missing `RepaintBoundary` around a small animating region inside a large static one.

**First-run-only stutter** is shader compilation, not your code. It reproduces only in profile/release
on a cold run. Impeller (default on iOS, and on Android for recent versions) largely removes this —
check which renderer the app actually uses before chasing it.

### 3. Fix one thing at a time

Then re-measure. Batching five optimisations means you cannot tell which one worked — or which one
made it worse.

### 4. Lists specifically

`ListView.builder`/`SliverList` (never a `Column` in a `SingleChildScrollView` for long content) ·
`itemExtent`/`prototypeItem` when heights are uniform — it skips layout entirely · `const` items ·
`RepaintBoundary` on complex items · keep item `build` cheap, do formatting in the model.

### 5. Startup and memory

```bash
flutter run --profile --trace-startup
```
Deferred components for heavy features · lazy DI · no blocking IO before the first frame.
Memory: DevTools Memory tab — watch for growth that never returns after navigating away, which means
an undisposed controller or a retained listener.

## Verification gate

Gate 5. Before and after, same device, same interaction, profile mode:

```
Surface: order list scroll, iPhone 16 Pro, profile mode

BEFORE  worst frame 41.2ms · 14 dropped frames / 120 · raster-bound
AFTER   worst frame  9.8ms ·  0 dropped frames / 120

Changes:
  1. ClipRRect per row → BorderRadius on the row decoration   (raster 31ms → 11ms)
  2. itemExtent: 72 on the ListView                            (ui 12ms → 7ms)
  3. RepaintBoundary around the animated badge                 (raster 11ms → 9.8ms)

Gate 1  PASS  goldens unchanged — no visual change
Gate 5  PASS
```

If you cannot produce the before/after numbers — no device, no DevTools — **report Gate 5 as SKIPPED**
and label any changes as unverified. Do not present a plausible optimisation as a fix.
