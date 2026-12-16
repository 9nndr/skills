# Desktop Feel Cheatsheet

| Problem | Solution | Rule |
| --- | --- | --- |
| Hand cursor on every button | `cursor: default`; `pointer` only for links that leave the app | DN-01 |
| Dragging across the sidebar turns it blue | `user-select: none` on chrome, content stays selectable | DN-03 |
| Can't copy an error message | Make errors, IDs, logs and cells selectable | DN-04 |
| Icons leave a ghost image when dragged | `draggable="false"` / `-webkit-user-drag: none` | DN-05 |
| Right-click shows "Reload / Inspect" | Block `contextmenu` in production, keep it in inputs | DN-06 |
| The whole window bounces | Root `overflow: hidden` + `overscroll-behavior: none` | DN-09 |
| Content feels dead on macOS | Inner scrollers `overscroll-behavior: contain` | DN-10 |
| Blue outline after every click | `:focus-visible` instead of `:focus` | DN-12 |
| White flash on launch | Start hidden, show after first paint, theme `backgroundColor` | DN-13 |
| Links open inside the app | Navigation guard → system browser | DN-14 |
| Dark app, white scrollbars | `color-scheme: dark` on `html` | DN-17 |
| Force-click opens a Safari preview | `allowLinkPreview: false` | DN-20 |
| Thick scrollbars on Windows 11 | `scrollBarStyle: "fluentOverlay"` | DN-21 |
| `confirm()` box looks like a browser | Native dialog with verb labels | DN-22 |
| Dropped file replaces the whole app | Document-level drop guard | DN-23 |
| Can't drag a frameless window | Drag region + `core:window:allow-start-dragging` | WC-02 |
| Traffic lights don't line up | `Overlay` + `trafficLightPosition` + left padding | WC-04 |
| Lost Snap Layouts on Windows | Keep native decorations or use a snap-layout plugin | WC-06 |
| Fake frosted glass is slow | `windowEffects` (vibrancy / mica) instead of `backdrop-filter` | WC-08 |
| Window shrinks until the layout breaks | `minWidth` / `minHeight` | WC-10 |
| Dark app, light title bar | `setTheme()` on the window when the theme changes | WC-12 |
| Frameless window is a flat rectangle on Windows | Keep `shadow: true` | WC-15 |
| Launching again opens a second copy | Single instance, focus the running window | DI-01 |
| Quit loses unsaved changes | One unsaved-changes check for close and quit | DI-03 |
| Notification prompt on first launch | Ask when the user enables a notification | DI-07 |
| App restarts itself to update | "Restart to update", user's choice | DI-10 |
| Looks like a website, buttons are huge | Desktop control heights and 13px base text | DD-01, DD-03 |
| ⌘C / ⌘V stopped working | Put the Edit menu back into the custom menu | NM-01 |
| Ctrl+D works on macOS too | Use the platform modifier only | DK-01 |
| Blur is unusable on Linux | Drop or reduce blur on WebKitGTK | WQ-02 |
| Drag-and-drop sorting dead on Windows | `dragDropEnabled: false` | WQ-04 |
| Blank window in development | Fixed port for the server the shell loads | WQ-09 |
| Dark mode ignored on Linux | `color-scheme` + in-app theme setting + shell theme | WQ-13 |
