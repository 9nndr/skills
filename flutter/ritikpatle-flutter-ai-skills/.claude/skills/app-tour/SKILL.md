---
name: app-tour
description: A first-run guided tour with showcaseview — registering and starting it once, step order, spotlight steps vs full-screen gesture-hint cards, GlobalKeys that must be mounted once, pausing ads/popups during the tour, and testing steps. Use when adding, removing, reordering or restyling tour hints, or writing tests that find tour steps.
---

# First-run app tour (showcaseview)

## Look first

Find where `ShowcaseView.register(...)` and `startShowCase([...])` are called (usually the main
shell) and the flag that records the tour was seen.

## Setup

- Register once with `onFinish` / `onDismiss` (both mark the tour as seen) and
  `skipIfTargetNotPresent: true`.
- `startShowCase([keys…])` — **the list order is the tour order.**
- Show it only once (a preferences flag) and pause anything that would interrupt it (ads, popups),
  resuming them when it ends.

## Steps

- Keys are `static final GlobalKey`s on the widget that owns the target. A `GlobalKey` may be
  mounted only once — in lists, give it to the first item only.
- `skipIfTargetNotPresent` silently skips missing targets — make sure each target is on screen when
  the tour starts.
- **Spotlight step:** `Showcase(key:, title:, description:, child:)` around the real widget.
- **Gesture hint, no spotlight:** `Showcase.withWidget` on a zero-size `SizedBox.shrink()` anchor
  with your own hint card as `container` (e.g. a phone sketch with an animated finger and arrow,
  drawn in code). A zero-size target dims the whole screen evenly. A custom container swallows
  taps, so call `ShowcaseView.get().next()` from it.
- Text from localizations; animations respect reduced motion.

## Testing

showcaseview keeps the key in `Showcase.showcaseKey`, not `widget.key`:
`find.byWidgetPredicate((w) => w is Showcase && w.showcaseKey == key, skipOffstage: false)`.

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
