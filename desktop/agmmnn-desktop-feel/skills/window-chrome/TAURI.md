# window-chrome — Tauri v2

Read when the project has `src-tauri/`. Checked against Tauri 2.x docs, 2026-11. Items marked **verify** were not confirmed in a running app.

## WC-01

Tauri merges `tauri.macos.conf.json`, `tauri.windows.conf.json` and `tauri.linux.conf.json` over `tauri.conf.json` with JSON Merge Patch. **Arrays are replaced, not merged**: a platform file that touches `app.windows` must repeat the whole window object.

`tauri.conf.json` (native decorations everywhere by default):

```json
{ "app": { "windows": [{ "label": "main", "title": "App", "width": 1200, "height": 800, "minWidth": 720, "minHeight": 480 }] } }
```

`tauri.macos.conf.json`:

```json
{
  "app": {
    "windows": [{
      "label": "main", "title": "App", "width": 1200, "height": 800, "minWidth": 720, "minHeight": 480,
      "titleBarStyle": "Overlay",
      "hiddenTitle": true,
      "trafficLightPosition": { "x": 18, "y": 24 }
    }]
  }
}
```

In the frontend, branch layout on the platform the shell reports (`platform()` from `@tauri-apps/plugin-os`), not on the user agent.

## WC-02

Mark the empty title-bar area:

```tsx
<header data-tauri-drag-region className="titlebar">
  <span data-tauri-drag-region className="title">Inbox</span>
  <button>…</button> {/* not a drag region: stays clickable */}
</header>
```

In Tauri v2 the attribute applies to the element it is on, not its children. Put it on the background and on non-interactive children (titles, spacers); leave buttons, inputs and tabs without it. That also solves WC-03.

Capability (`src-tauri/capabilities/default.json`):

```json
{ "permissions": ["core:default", "core:window:allow-start-dragging"] }
```

For custom behavior, start the drag yourself:

```ts
import { getCurrentWindow } from "@tauri-apps/api/window"

titlebar.addEventListener("mousedown", (e) => {
  if (e.buttons !== 1 || (e.target as Element).closest("button, input, [role=tab]")) return
  if (e.detail === 2) void getCurrentWindow().toggleMaximize() // WC-14
  else void getCurrentWindow().startDragging()
})
```

## WC-04

`trafficLightPosition` needs Tauri 2.4+, `titleBarStyle: "Overlay"` and `decorations: true`. It is set in config; there is no documented runtime setter, so a toolbar whose height changes at runtime can't move the buttons with it. Pick `y` so the buttons' center matches the toolbar's center, then match the CSS `padding-left`. **Verify** on macOS: the inset differs slightly between macOS versions.

## WC-05

```ts
import { getCurrentWindow } from "@tauri-apps/api/window"

const win = getCurrentWindow()
const sync = async () => {
  document.documentElement.dataset.fullscreen = String(await win.isFullscreen())
}
await sync()
await win.onResized(sync)
```

## WC-06

Tauri v2 has no Windows equivalent of Electron's `titleBarOverlay` (upstream issue tauri#4531). Options if the design needs a custom caption bar on Windows:

- `tauri-plugin-decorum` — overlay title bar, Snap Layouts, macOS traffic-light inset. Last release seen: 2024; **verify** it supports the installed Tauri version.
- `tauri-plugin-snap-layout`, `tauri-plugin-frame` — Windows-only; place a native child window over your maximize button so the OS hit test returns `HTMAXBUTTON`.

Snap Layouts need Windows 11. Test on real Windows 11 hardware or a VM; nothing about this is visible from code.

## WC-07

Known limitation of `titleBarStyle: "Overlay"`: no fix. Mention it to the user when choosing Overlay.

## WC-08

```json
{
  "app": {
    "macOSPrivateApi": true,
    "windows": [{
      "transparent": true,
      "windowEffects": { "effects": ["sidebar"], "state": "followsWindowActiveState" }
    }]
  }
}
```

Effect values (2026-11): macOS `sidebar`, `headerView`, `sheet`, `windowBackground`, `hudWindow`, `fullScreenUI`, `tooltip`, `contentBackground`, `underWindowBackground`, `underPageBackground`, `liquidGlassRegular` / `liquidGlassClear` (macOS 26+); Windows 11 `mica`, `micaDark`, `micaLight`, `tabbed`, `tabbedDark`, `tabbedLight`; Windows `blur`, `acrylic`. Put platform-specific effects in the platform config files (WC-01).

`macOSPrivateApi` uses private macOS APIs; Mac App Store review may reject it. Say so if the app targets the App Store.

## WC-09

Window: `"transparent": true`. macOS: `"app": { "macOSPrivateApi": true }`. CSS: transparent `html`, `body` and the framework root. Paint opaque backgrounds only on the regions that should be opaque.

## WC-10

`minWidth` / `minHeight` on the window. Choose the width at which the layout collapses gracefully, not the design width.

## WC-11

`tauri-plugin-window-state` saves and restores size, position, maximized and fullscreen state.

```bash
npm run tauri add window-state
```

```rust
.plugin(tauri_plugin_window_state::Builder::default().build())
```

When the window starts hidden (DN-13), don't let the plugin show it before the page paints: restore without the visibility flag. **Verify** the flag name in the installed plugin version:

```rust
use tauri_plugin_window_state::StateFlags;

.plugin(
    tauri_plugin_window_state::Builder::default()
        .with_state_flags(StateFlags::all() & !StateFlags::VISIBLE)
        .build(),
)
```

## WC-12

```ts
import { getCurrentWindow } from "@tauri-apps/api/window"

// app theme: "light" | "dark" | "system"
function applyNativeTheme(theme: "light" | "dark" | "system") {
  void getCurrentWindow().setTheme(theme === "system" ? null : theme)
}
```

Needs `core:window:allow-set-theme`. Listen to `onThemeChanged` only when the app follows the system theme. **Verify** on Windows: the caption buttons must switch with the theme.

## WC-13

```json
{ "app": { "windows": [{ "label": "palette", "acceptFirstMouse": true }] } }
```

macOS only. Leave it off for main windows.

## WC-14

With `data-tauri-drag-region`, double-click toggles maximize when the capability includes `core:window:allow-internal-toggle-maximize` (**verify** in the installed version). With a manual handler, use `toggleMaximize()` as in WC-02. On macOS with an Overlay title bar, the OS handles double-click per the user's "double-click a window's title bar to" setting.

## WC-15

`shadow` defaults to `true`. On an undecorated Windows window it adds the system shadow, a 1px white border, and rounded corners on Windows 11. On decorated windows `false` has no effect (the shadow is always on), and Linux doesn't support it.

```json
{ "app": { "windows": [{ "decorations": false, "shadow": true }] } }
```

Tauri exposes no setting for the border color. **Verify** on Windows 10 and 11, in light and dark themes, that the border reads as part of the frame. Remove an explicit `"shadow": false` unless the window is meant to float without a frame (an overlay, a HUD).
