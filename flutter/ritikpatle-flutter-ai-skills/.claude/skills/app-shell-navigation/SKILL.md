---
name: app-shell-navigation
description: The main app shell — top-level sections in tabs (bottom bar, nav rail or drawer) that keep their state, pausing hidden sections, an optional floating action menu, and the behaviour every main screen shares (offline gate, back-to-exit, app-wide overlays that fade and stop being tappable when another one covers them). Use when changing top-level navigation, tab behaviour, the exit flow, an action menu, or anything every main screen shares, including overlapping floating elements. For the list of must-have app behaviours, see `app-essentials`.
---

# App shell and navigation

## Look first

Find the shell page/scaffold and its ViewModel, the navigation widget (bottom bar, rail, drawer),
any floating action button or menu, and what the app root already mounts above every route
(overlays, gates, listeners). Match what exists before adding a new pattern.

## Top-level sections

- One shell route holds the top-level sections; the sections are tabs inside it, not routes.
- `IndexedStack` keeps each section's state (scroll position, loaded data). Wrap each section in
  `TickerMode(enabled: isActive)` so a hidden section stops animations and media.
- Bottom bar for 3–5 sections on phones; a `NavigationRail` on wide screens; a drawer only when
  there are more destinations than a bar can hold.
- Items use existing icons (filled when active, outlined when not) and localized labels.
- Keep the selected section in the shell's ViewModel, so links and notifications can switch it.

## Custom or floating bars (if the app has one)

- Expose the bar's height and its animation duration/curve from one place; content padding and
  any floating button position themselves from those, plus a small gap, on every device and
  system-navigation mode (gesture bar, 3-button bar).
- If it shrinks on scroll, animate size and padding together and keep labels from overflowing
  (`FittedBox(scaleDown)`).

## Floating action menu (if the app has one)

- Opens an overlay with a dimmed or blurred backdrop and labelled actions; the close button sits
  exactly where the open button was (measure the button's rect).
- Each whole row is one tap target (`MergeSemantics`, button semantics, opaque hit area).
- Report open/closed, so other app-wide floating elements can step out of the way.
- Entries come as a list (icon, label, action); actions for features switched off by remote config
  are hidden, not greyed out — in the menu and anywhere else the same feature is linked, from the
  same flag.
- Separate sections of the app belong in navigation or the menu; Settings holds preferences and
  may link to them, but is never their only entry point.
- **Motion:** one `AnimationController` drives everything (about 300 ms open, 200 ms close):
  backdrop, staggered entries (fade + small rise + slight scale, `Interval` per entry, nearest the
  button first), and the button's icon turning into a close icon. Closing plays it backwards before
  the overlay is removed; taps are ignored while closing. An action navigates at once and the menu
  folds away over the new page. With reduced motion, appear and disappear without animating.

## Shared behaviour

Each of these is optional; `app-essentials` says when an app needs it.

- **Offline:** an app-wide connectivity Cubit drives an offline gate or banner, mounted once.
- **Back from the first section:** an exit confirmation (`PopScope`), or return to the first
  section first if another one is selected.
- **App-wide overlays** (banners, popups, mini players): mounted once at the app root or in the
  shell, aware of each other, and paused during a first-run tour. When one covers another, fade the
  covered one out and make it untappable (`IgnorePointer`/`AbsorbPointer`) at the same time — never
  just visually hidden, or a tap can fall through to it. A draggable one (e.g. a mini player)
  follows the finger but stays clamped so part of it is always on-screen. Patterns and tests for
  this: `ui-layout-widgets`, `testing`.
- **Feedback for app-wide changes** (language, theme): a short, non-blocking confirmation.

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
