# desktop-native — Tauri v2

Read when the project has `src-tauri/`. Config lives in `src-tauri/tauri.conf.json`, permissions in `src-tauri/capabilities/*.json`, the builder in `src-tauri/src/lib.rs`.

Checked against Tauri 2.x docs, 2026-11. Config keys change between minor versions; if a key is rejected, check the installed version's config reference before inventing a workaround.

## DN-06, DN-08

The guards need two answers from the shell: are we inside Tauri, and is this a release build.

- Inside Tauri: `isTauri()` from `@tauri-apps/api/core`.
- Release build: with `tauri dev` and a `devUrl`, the frontend comes from the dev server and `import.meta.env.PROD` is false, so the bundler flag happens to match. When development loads a built frontend instead (no `devUrl`, or `frontendDist` served in dev), it doesn't. Then hand the Rust build type to the page once, at startup:

```rust
.setup(|app| {
    let release = !cfg!(debug_assertions);
    if let Some(window) = tauri::Manager::get_webview_window(app, "main") {
        let _ = window.eval(&format!("window.__APP_RELEASE__ = {release}"));
    }
    Ok(())
})
```

`eval` runs after the page starts loading, so read the flag when the guards are installed (on first input is enough), not at module load. A Tauri command that returns `!cfg!(debug_assertions)` works too. **Verify** the timing in your version.

## DN-07

Page zoom hotkeys are off by default. If the project turned them on, turn them off unless zoom is a feature:

```json
{ "app": { "windows": [{ "zoomHotkeysEnabled": false }] } }
```

When on: Windows uses WebView2's own zoom control; macOS and Linux get an injected polyfill (⌘/Ctrl +/−, 20% steps) that needs the `core:webview:allow-set-webview-zoom` permission.

## DN-08

On Windows, WebView2 handles browser accelerator keys (reload, print, find, zoom, DevTools) itself. Turn them off for the window in addition to the JavaScript guard:

```json
{ "app": { "windows": [{ "browserAcceleratorKeys": false }] } }
```

This affects development too; if you rely on F5 while developing on Windows, set it only for release builds (a build-time config override), the same way the JavaScript guards follow the release flag above. DevTools are already disabled in release builds unless the `devtools` Cargo feature is enabled.

Verify on Windows: press F5, Ctrl+R, Ctrl+P, Ctrl+F in a release build.

## DN-13

Start hidden, show after the page has painted, and paint the native window with the app's background so even the first frame matches.

```json
{
  "app": {
    "windows": [{
      "label": "main",
      "visible": false,
      "backgroundColor": "#0a0a0a"
    }]
  }
}
```

Show it from Rust when the page finishes loading:

```rust
use tauri::webview::PageLoadEvent;

tauri::Builder::default()
    .on_page_load(|webview, payload| {
        if webview.label() == "main" && matches!(payload.event(), PageLoadEvent::Finished) {
            let _ = webview.window().show();
        }
    })
```

Two caveats:

1. **"Load finished" is not "React rendered".** For a client-rendered app the first frame after load can still be empty. If a blank frame is visible, show the window from the frontend after the first render instead (needs `core:window:allow-show` in the capability file):

   ```ts
   import { getCurrentWindow } from "@tauri-apps/api/window"

   requestAnimationFrame(() => requestAnimationFrame(() => {
     void getCurrentWindow().show()
   }))
   ```

2. **A window that never shows is worse than a flash.** If the page fails to load, the user sees nothing. Add a fallback:

   ```rust
   .setup(|app| {
       if let Some(window) = tauri::Manager::get_webview_window(app, "main") {
           std::thread::spawn(move || {
               std::thread::sleep(std::time::Duration::from_secs(3));
               let _ = window.show();
           });
       }
       Ok(())
   })
   ```

`backgroundColor` is one value. If the app follows the OS theme, pick the color for the more common theme, or set it at runtime with `setBackgroundColor` before showing.

Verify on each OS: cold-launch a release build in dark mode.

## DN-14

Two layers. The shell guard catches every navigation; the click handler keeps modifier clicks and `download` links behaving.

Shell guard (needs `tauri-plugin-opener`):

```rust
use tauri_plugin_opener::OpenerExt;

fn external_navigation_plugin<R: tauri::Runtime>() -> tauri::plugin::TauriPlugin<R> {
    tauri::plugin::Builder::<R>::new("external-navigation")
        .on_navigation(|webview, url| {
            let internal_host = matches!(
                url.host_str(),
                Some("localhost") | Some("127.0.0.1") | Some("::1") | Some("tauri.localhost")
            );
            if url.scheme() == "tauri" || internal_host {
                return true; // app content: macOS/Linux tauri://localhost, Windows http(s)://tauri.localhost, dev server
            }
            if matches!(url.scheme(), "http" | "https" | "mailto" | "tel") {
                let _ = webview.opener().open_url(url.as_str(), None::<&str>);
                return false;
            }
            if url.scheme() == "file" {
                return false; // a dropped file must not replace the app (DN-23)
            }
            true
        })
        .build()
}

// .plugin(tauri_plugin_opener::init())
// .plugin(external_navigation_plugin())
```

Click handler (frontend, mounted once at the root):

```ts
import { openUrl } from "@tauri-apps/plugin-opener"

document.addEventListener("click", (event) => {
  if (event.defaultPrevented || event.button !== 0) return
  const anchor = (event.target as Element | null)?.closest?.("a[href]")
  if (!(anchor instanceof HTMLAnchorElement) || anchor.hasAttribute("download")) return
  const url = new URL(anchor.href, location.href)
  const external = url.protocol === "mailto:" || url.protocol === "tel:" ||
    (/^https?:$/.test(url.protocol) && url.origin !== location.origin)
  if (!external) return
  event.preventDefault()
  void openUrl(url.href)
}, true)
```

Add the internal hosts your app really uses (a local API server on another port is internal). Verify: click an external link, a `mailto:`, and `window.location = "https://…"` from DevTools.

## DN-16

WebView2's autofill ("Suggestions") may ignore `autocomplete="off"`. Turn general autofill off for the window (Windows only; it does not disable password or credit-card autofill):

```json
{ "app": { "windows": [{ "generalAutofillEnabled": false }] } }
```

Verify on Windows: focus a text field you typed in before and check no suggestion list appears.

## DN-18

Mirror the window focus into an attribute on `<html>`:

```ts
import { getCurrentWindow } from "@tauri-apps/api/window"

const win = getCurrentWindow()
const set = (focused: boolean) => {
  document.documentElement.dataset.windowFocused = String(focused)
}
set(await win.isFocused())
await win.onFocusChanged(({ payload }) => set(payload))
```

The default window capability normally covers `isFocused` and focus events; if the call is rejected, add the matching `core:window:allow-*` permission. Verify on each OS by switching to another app.

## DN-20

Link previews are on by default on macOS 14+ (WKWebView `allowsLinkPreview`):

```json
{ "app": { "windows": [{ "allowLinkPreview": false }] } }
```

For windows created from code, use `allow_link_preview(false)` on the builder. Verify on macOS: force-click a link.

## DN-21

```json
{ "app": { "windows": [{ "scrollBarStyle": "fluentOverlay" }] } }
```

Windows only; needs WebView2 Runtime 125.0.2535.41 or newer and does nothing on older runtimes. Every webview that shares the same data directory must use the same value. Ignored on macOS and Linux, so it is safe in the base config. Verify on Windows 11: scrollbars are thin and expand on hover.

## DN-22

```bash
npm run tauri add dialog
```

```ts
import { ask, message } from "@tauri-apps/plugin-dialog"

await message("The export finished.", { title: "Export", kind: "info" })
const confirmed = await ask("Delete “Project A”? This can't be undone.", {
  title: "Delete Project",
  kind: "warning",
  okLabel: "Delete",
  cancelLabel: "Cancel",
})
```

Needs the dialog permissions in the capability file (`dialog:default`, or `dialog:allow-message` / `dialog:allow-ask`). **Verify** the option names against the installed plugin version.

## DN-23

With `dragDropEnabled` on (the default), Tauri handles OS file drops itself and emits drag-drop events instead of letting the web view open the file, so the window doesn't navigate. Turning it off for HTML5 drag and drop (WQ-04) hands drops back to the engine; then the document-level guard in SKILL.md is required. The `on_navigation` guard from DN-14 is the backstop: it refuses `file://` navigations.

Verify on each OS: drag an image from the file manager onto the header, the sidebar and an empty area. The app stays put; real drop zones still work.
