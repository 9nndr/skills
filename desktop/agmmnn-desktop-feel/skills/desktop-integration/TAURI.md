# desktop-integration — Tauri v2

Read when the project has `src-tauri/`. Checked against Tauri 2.x docs, 2026-11. Items marked **verify** were not confirmed in a running app; check them against the installed plugin versions.

Add plugins with the CLI so Cargo, npm and capabilities stay in sync:

```bash
npm run tauri add single-instance
```

## DI-01

Register the single-instance plugin **first**, before every other plugin. Desktop only.

```rust
use tauri::{Emitter, Manager};

let mut builder = tauri::Builder::default();

#[cfg(desktop)]
{
    builder = builder.plugin(tauri_plugin_single_instance::init(|app, args, _cwd| {
        if let Some(window) = app.get_webview_window("main") {
            let _ = window.unminimize();
            let _ = window.show();
            let _ = window.set_focus();
        }
        let _ = app.emit("second-instance", args); // DI-02: let the frontend handle URLs / paths
    }));
}
```

Verify on each OS: launch the built app, minimize it, launch it again.

## DI-02

Deep links: enable the `deep-link` feature on single-instance so links on Windows and Linux reach the running instance.

```toml
# src-tauri/Cargo.toml
tauri-plugin-single-instance = { version = "2", features = ["deep-link"] }
tauri-plugin-deep-link = "2"
```

```json
{ "plugins": { "deep-link": { "desktop": { "schemes": ["myapp"] } } } }
```

```ts
import { getCurrent, onOpenUrl } from "@tauri-apps/plugin-deep-link"

const initial = await getCurrent() // the URL that launched the app, if any
if (initial) initial.forEach(openUrl)
await onOpenUrl((urls) => urls.forEach(openUrl))
```

On Windows and Linux the scheme is registered by the installer; during development it may need runtime registration (**verify** `register_all()` in the deep-link plugin docs for your version).

File associations: declare them in `bundle.fileAssociations`. Opened files arrive differently per OS:

- macOS: `RunEvent::Opened { urls }` in the app's run loop (**verify**).
- Windows / Linux: as a path in the process arguments — `std::env::args()` on first launch, the single-instance `args` on later launches.

```json
{ "bundle": { "fileAssociations": [{ "ext": ["md"], "name": "Markdown Document", "role": "Editor" }] } }
```

Normalize all of these into one `openFile(path)` in the frontend.

## DI-03

Window close: the handler may be async; the window closes unless `preventDefault()` is called. Destroying the window after the handler needs `core:window:allow-destroy` (**verify** in your capability file).

```ts
import { getCurrentWindow } from "@tauri-apps/api/window"

await getCurrentWindow().onCloseRequested(async (event) => {
  if (!isDirty()) return
  const choice = await askSaveChanges() // "save" | "discard" | "cancel", in-app dialog
  if (choice === "cancel") return event.preventDefault()
  if (choice === "save") await save()
})
```

Three choices (Save / Don't Save / Cancel) need an in-app dialog, or the dialog plugin's custom buttons if your version supports them (**verify**).

Quit: replace the predefined Quit menu item with a custom one that asks the frontend first.

```rust
let quit = tauri::menu::MenuItemBuilder::with_id("quit", "Quit App")
    .accelerator("CmdOrCtrl+Q")
    .build(app)?;
// in on_menu_event:
if event.id() == "quit" {
    let _ = app.emit("quit-requested", ());
}
```

```ts
import { listen } from "@tauri-apps/api/event"
import { exit } from "@tauri-apps/plugin-process"

await listen("quit-requested", async () => {
  if (await confirmAllDirtyWindows()) await exit(0)
})
```

Use the same `quit-requested` path for the tray's Quit item. Other exits (Dock → Quit, logout) arrive as `RunEvent::ExitRequested`; call `api.prevent_exit()` there and emit the same event (**verify** which exits can be prevented on each OS).

## DI-04

Tauri 2.2+:

```ts
import { getCurrentWindow } from "@tauri-apps/api/window"

const win = getCurrentWindow()
await win.setBadgeCount(count > 0 ? count : undefined) // macOS, Linux (launcher support varies)
```

macOS can also show text with `setBadgeLabel`. Windows has no count badge: use `setOverlayIcon` with a small pre-rendered icon (a dot or a number), and clear it at zero. **Verify** clearing behavior on each OS.

## DI-05

```ts
import { getCurrentWindow, ProgressBarStatus } from "@tauri-apps/api/window"

const win = getCurrentWindow()
await win.setProgressBar({ status: ProgressBarStatus.Normal, progress: 42 }) // 0–100
await win.setProgressBar({ status: ProgressBarStatus.Indeterminate })
await win.setProgressBar({ status: ProgressBarStatus.Error })
await win.setProgressBar({ status: ProgressBarStatus.None }) // clear when done
```

On macOS and Linux the progress is app-wide, not per window. On Linux it works only on desktops with libunity support. **Verify** the value range in your version.

## DI-06

Use `tauri-plugin-drag` (CrabNebula) for files on disk:

```ts
import { startDrag } from "@crabnebula/tauri-plugin-drag"

element.addEventListener("dragstart", (e) => {
  e.preventDefault()
  void startDrag({ item: [file.path], icon: file.thumbnailPath })
})
```

For files that don't exist yet on macOS, `tauri-plugin-dragout` uses file promises. **Verify** package names and the Windows Explorer drop target for your versions.

## DI-07

```ts
import { isPermissionGranted, requestPermission, sendNotification } from "@tauri-apps/plugin-notification"
import { getCurrentWindow } from "@tauri-apps/api/window"

async function notify(title: string, body: string) {
  if (await getCurrentWindow().isFocused()) return showToast(title, body) // foreground: in-app
  if (!(await isPermissionGranted())) return
  sendNotification({ title, body })
}

// Ask when the user turns the feature on, not at launch:
async function enableExportNotifications() {
  if (!(await isPermissionGranted())) await requestPermission()
}
```

## DI-08

```ts
import { getCurrentWindow } from "@tauri-apps/api/window"

function updateTitle(doc: { name: string; dirty: boolean }) {
  const title = isMac
    ? `${doc.name}${doc.dirty ? " — Edited" : ""}`
    : `${doc.dirty ? "*" : ""}${doc.name} - ${APP_NAME}`
  void getCurrentWindow().setTitle(title)
}
```

Needs `core:window:allow-set-title`. With an Overlay title bar and `hiddenTitle` (WC-04), the native title isn't visible; show the same text in your toolbar and keep `setTitle` for the Window menu, Mission Control and the taskbar.

## DI-09

```rust
.plugin(tauri_plugin_autostart::init(
    tauri_plugin_autostart::MacosLauncher::LaunchAgent,
    None,
))
```

```ts
import { disable, enable, isEnabled } from "@tauri-apps/plugin-autostart"

const enabled = await isEnabled() // read the real state when Settings opens
async function setOpenAtLogin(on: boolean) {
  await (on ? enable() : disable())
}
```

Never call `enable()` outside the user's toggle.

## DI-10

```ts
import { check } from "@tauri-apps/plugin-updater"
import { relaunch } from "@tauri-apps/plugin-process"

const update = await check() // in the background, e.g. after launch settles
if (update) {
  await update.download() // quietly, or after one consent
  showRestartToUpdateBanner(async () => {
    if (!(await confirmAllDirtyWindows())) return // DI-03
    await update.install()
    await relaunch()
  })
}
```

On Windows, installing runs the installer and closes the app, so only call `install()` after the user chose to restart (**verify** the install modes in your updater config).
