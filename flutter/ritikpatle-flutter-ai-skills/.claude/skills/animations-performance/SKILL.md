---
name: animations-performance
description: Smooth, battery-friendly motion and performance — implicit vs explicit animations, shared durations and curves, reduced motion, pausing hidden work with TickerMode, keeping expensive things from restarting on rebuild, avoiding jank, disposal and memory, and isolates for heavy work. Use for any animation, transition, scroll effect, jank, memory growth, or "app feels slow" issue.
---

# Animations and performance

## Motion

- Prefer implicit animations (`AnimatedContainer`, `AnimatedOpacity`, `AnimatedPadding`,
  `TweenAnimationBuilder`); use an `AnimationController` for loops or gesture-driven motion.
- Elements that move together share one duration and curve — expose them as constants on the
  widget that owns the motion and reuse them. A fade paired with an overlay uses the overlay's
  timing.
- Animating a size: wrap content in `ClipRect` + `FittedBox(scaleDown)` so nothing overflows
  mid-animation.
- Reduced motion (`MediaQuery.disableAnimationsOf`): stop loops, show the final state.

## Let the app go idle

- Every animation uses a `TickerProvider`, never `Timer.periodic`, so `TickerMode` can pause it.
- Hidden tabs in an `IndexedStack` keep running — wrap each in
  `TickerMode(enabled: isVisible)`.
- Pause video and other heavy work when off screen or when the app is backgrounded.

## Rebuilds and jank

- Keep state low in the tree; split large `build` methods into widgets; `const` everywhere.
- Something that must not restart on unrelated rebuilds (a ticker, a player) keeps its state above
  the part that rebuilds and only repaints per frame.
- Long lists: builder constructors; images decoded at display size (`cacheWidth`).
- Profile in profile mode on a real low-end device before optimizing.

## Memory

- Dispose every controller, focus node, subscription and timer you create.
- Check `mounted` after `await`; don't keep `BuildContext` in long-lived callbacks.
- Move heavy parsing to `compute` / `Isolate.run`.
- On the OS low-memory signal, clear the image cache and report it.

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
