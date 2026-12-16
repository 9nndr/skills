<!-- Copied from skills/desktop-native/DIAGNOSE.md by scripts/sync-shared.mjs. Edit the source, not this file. -->

# Diagnostic snippet

Use when a rule can only be verified in the running app. Ask the user to run one of these and paste the JSON back.

## 1. Console version (no code changes)

Paste into the app's DevTools console (right-click → Inspect in a development build, or ⌥⌘I / Ctrl+Shift+I).

```js
(() => {
  const mq = (q) => matchMedia(q).matches
  const cs = (sel) => {
    const el = document.querySelector(sel)
    if (!el) return null
    const s = getComputedStyle(el)
    return { cursor: s.cursor, userSelect: s.userSelect || s.webkitUserSelect, overflowY: s.overflowY, overscroll: s.overscrollBehaviorY }
  }
  const scrollers = [...document.querySelectorAll("*")].filter((el) => {
    const s = getComputedStyle(el)
    return /(auto|scroll)/.test(s.overflowY) && el.scrollHeight > el.clientHeight
  }).map((el) => el.tagName.toLowerCase() + (el.id ? "#" + el.id : "") + (el.className && typeof el.className === "string" ? "." + el.className.trim().split(/\s+/).slice(0, 3).join(".") : ""))

  const report = {
    userAgent: navigator.userAgent,
    tauri: "__TAURI_INTERNALS__" in window,
    viewport: `${innerWidth}×${innerHeight} @${devicePixelRatio}x`,
    colorScheme: { system: mq("(prefers-color-scheme: dark)") ? "dark" : "light", css: getComputedStyle(document.documentElement).colorScheme, htmlClass: document.documentElement.className },
    a11y: { reducedMotion: mq("(prefers-reduced-motion: reduce)"), reducedTransparency: mq("(prefers-reduced-transparency: reduce)"), contrastMore: mq("(prefers-contrast: more)"), forcedColors: mq("(forced-colors: active)") },
    input: { hover: mq("(hover: hover)"), finePointer: mq("(pointer: fine)") },
    html: cs("html"), body: cs("body"), button: cs("button"), nav: cs("nav, aside"),
    scrollers,
    windowFocusedAttr: document.documentElement.dataset.windowFocused ?? null,
  }
  copy?.(JSON.stringify(report, null, 2))
  return report
})()
```

`copy()` is available in Chromium and Safari DevTools consoles; if it isn't, copy the logged object.

What it answers: DN-01/02 (cursor), DN-03/04 (selection), DN-09/10/11 (scroll owners and overscroll), DN-17 (color-scheme), DN-18 (focus attribute), WQ-01 (engine via user agent).

## 2. Window state (Tauri, development only)

The console can't import `@tauri-apps/api`. To read window state, add this temporarily and run `await desktopFeelWindow()` in the console:

```ts
// src/dev/diagnose.ts — import once from the root in development only
import { getCurrentWindow, currentMonitor } from "@tauri-apps/api/window"

if (import.meta.env.DEV) {
  ;(window as any).desktopFeelWindow = async () => {
    const w = getCurrentWindow()
    const [inner, outer, scale, focused, decorated, fullscreen, maximized, theme, monitor] = await Promise.all([
      w.innerSize(), w.outerSize(), w.scaleFactor(), w.isFocused(), w.isDecorated(),
      w.isFullscreen(), w.isMaximized(), w.theme(), currentMonitor(),
    ])
    return { label: w.label, inner, outer, scale, focused, decorated, fullscreen, maximized, theme,
      monitor: monitor && { name: monitor.name, size: monitor.size, scale: monitor.scaleFactor } }
  }
}
```

Remove it after diagnosing. What it answers: WC-04/05 (fullscreen), WC-10 (sizes), WC-12 (native theme vs app theme), DN-18 (focus).
