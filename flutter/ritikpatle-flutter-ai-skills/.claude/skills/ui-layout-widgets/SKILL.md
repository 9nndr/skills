---
name: ui-layout-widgets
description: Building and fixing screens — Row/Column-first layouts, fixing overflow and unbounded-size errors, matching a screenshot or design, safe areas and floating bars, choosing icons (Material, Cupertino, flutter_svg) without new assets, a separate loading skeleton per section with shimmer, adaptive empty/error messages (calm user copy vs. technical detail kept out of the UI), overlapping/floating widgets and hit-testing while covered, lottie animations, and rendering HTML content with flutter_widget_from_html_core and html. Use for any UI build, layout bug, overflow, icon choice, skeleton, loading state, empty/error message, overlapping widget, or HTML rendering.
---

# UI layout and widgets

## Look first

Find shared widgets (cards, error/empty widgets, skeleton helpers, image widget) and the asset
constants class before building anything new.

## Layout

- Start with `Row`/`Column` + `Expanded`/`Flexible`/`Spacer`; fixed sizes and `Stack` positioning
  only when the design truly needs them.
- **"RenderFlex overflowed":** make the child flexible, use `FittedBox(fit: BoxFit.scaleDown)` for
  short labels, or `ClipRect` while a size animates. Never paper over it with a bigger fixed size.
- **"Unbounded height/width":** a scrollable or `Expanded` inside an unbounded axis — give it a
  bounded parent (or `shrinkWrap` for short lists).
- System bars: `SafeArea` or `MediaQuery.paddingOf(context)`. Floating bars: give them a static
  helper that returns their height, and position content from it — never a guessed number.

## Matching a design or screenshot

Measure, then map to theme values (palette colours, text styles, a 4/8 px spacing grid). Check
light, dark, every language, and a small phone before calling it done.

## Icons and images

1. Material `Icons.*` (rounded variants look modern), 2. `CupertinoIcons.*`, 3. existing SVGs via
`flutter_svg` with asset-path constants. Draw small illustrations with `CustomPainter`. A new
asset file can go out in a patch when the release was built with Flutter 3.50.2+ (otherwise it
needs a store release) — see `shorebird-release`.

## Loading, empty and error

- **Every independently loaded section has its own loading placeholder** — never one shared or
  app-wide spinner blocking unrelated sections while only one of them is actually loading. Name it
  `<Thing>Skeleton` in that feature's `shimmers/`, shaped like the real widget it stands in for
  (same image ratio, same line widths and gaps), built from one shared shimmer-box/shimmer-group
  primitive so every skeleton on screen pulses together — never one shimmer animation per box.
  Still shapes when the OS asks for reduced motion.
- A skeleton for a page's very first load (nothing above it bounds its height yet) wraps itself in
  its own `SafeArea` + scroll view; the same shape reused inside an already-scrollable/`Expanded`
  slot (e.g. switching tabs or category) does not need either — a short comment says which case it
  is, so the difference isn't "fixed" by accident later.
- **Error and empty states share one adaptive widget**, sized from its parent's constraints: a
  compact row for a ticker/chip/banner, a card for a mid-size section, a full animated view for a
  whole page — so every section gets a message that fits instead of overflowing or leaving a gap.
  Give the two cases a different tone and action: an empty/"nothing found" result reads as a normal
  state with a **Refresh** action; a real failure reads as a problem with a **Retry** action and a
  callback.
- **What the user sees is never the technical reason.** Default to calm, localized copy ("Couldn't
  load — try again"); show the server's own text only when the server wrote it *for* an end user
  (e.g. a validation message) — never a raw exception, stack trace, status code or host name. The
  technical detail still has to exist for debugging; see `networking-api` for where it goes
  instead, and never into the widget tree.
- `lottie` for designed animations (e.g. a splash); keep files small.

## Floating and overlapping widgets

Anything that can sit on top of other content — a floating mini player, a popup/sticky ad, an
expanded action menu, a dragged card — has to behave like it's really on top, not just drawn on top:

- **Hidden means untappable.** When one floating element is covered by another (a menu opens over
  a mini player, a dialog opens over a banner), fade the covered one out **and** wrap it in
  `IgnorePointer`/`AbsorbPointer` at the same time, so taps pass through to whatever is now on top.
  Opacity alone still lets a tap meant for the new top layer silently hit the widget underneath.
- **A draggable floating widget clamps to the screen.** It can follow the finger 1:1, including
  partway past an edge while dragging, but never ends up fully off-screen — clamp its resting
  position so some part is always visible and reachable.
- **A tap on the floating widget's own control must not reach what's behind it** (e.g. tapping its
  mute or close icon toggles the player itself, not a card underneath). Give that control its own
  sized hit area, not the whole stack.
- App-wide floating elements (mini player, sticky banner, action menu) coordinate through a shared
  "something is covering me" flag rather than guessing from widget-tree order. Full rules for
  app-wide overlays: `app-shell-navigation`.
- **Test it:** `find.byType(TheCoveredWidget).hitTestable()` finds nothing while something covers
  it, and finds it again once uncovered; a tap on the overlapping widget's own control changes only
  its own state; a drag gesture pushed far past every edge still leaves part of the widget
  on-screen. Details: `testing`.

## One failing part never breaks the page

A page is made of sections (a header, a list, related items, an ad, a ticker). Each one loads,
fails and recovers **on its own**. One missing value or failed call must never turn the whole page
into an error screen, a red screen or a null crash.

- **Give each independently loaded section its own state**: its own Cubit or its own state field,
  with its own loading / loaded / unavailable cases. The page combines them; it never waits for all
  of them or fails when one fails.
- **Choose what a failed section shows, per section:**
  - It has a useful fallback from what the page already knows → show that (e.g. a profile header
    falls back to the name and first-letter avatar the page was opened with).
  - It is the page's main content → show an inline error with Retry *inside that section*; the rest
    of the page stays usable.
  - It is optional extra (stats, related items, an ad, a badge) → hide it. No empty box, no
    "0" for an unknown count.
- **Every field is optional in the UI.** Draw a line, chip, count or image only when its value
  exists and is valid (`if (x case final value?)`); fall back to an initial, an icon or nothing.
  Never `!` a value that came from the network.
- **Images always have a fallback** (`errorFallback` / initials / icon), never a broken-image box
  on a profile or tile.
- **Pull-to-refresh reloads every section**, and a section that already has data keeps showing it
  if the refresh fails.
- **Test it:** for each section, a widget test where only that section's call fails, asserting the
  other sections still render and `tester.takeException()` is null.
- **Test it for null too:** build the same widget/page from an entity with every optional field
  absent and assert it renders its fallback (an initial, an icon, a hidden chip — not a blank gap,
  a `null` string on screen, or a crash) with `tester.takeException()` still null.

## HTML content (flutter_widget_from_html_core, html)

- Clean first with `package:html`: detect real HTML, remove `<script>`, upgrade `http://` media,
  split into paragraphs if you insert things between them.
- Render with `HtmlWidget`; use `customWidgetBuilder` to swap embeds (videos) for native players
  and to insert inline content (e.g. ads) between paragraphs.
- Links inside HTML go through the app's link handler.

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
