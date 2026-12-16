# The Standards

Every change is measured against these. A violation is a finding.

1. **No browser tells.** No hand cursor on in-app controls, no I-beam on chrome, no browser context menu, no reload/print/find keys, no page zoom in production. (DN-01, DN-02, DN-06, DN-07, DN-08)
2. **Deliberate selection.** Chrome is not selectable; content (errors, IDs, logs, values, code) is. Both halves, always. (DN-03, DN-04)
3. **A fixed shell.** The window never scrolls as a whole. Each region owns one scroller. Content regions may bounce on macOS; chrome never moves. (DN-09, DN-10, DN-11)
4. **Keyboard-first focus.** Focus rings for keyboard focus only, never removed without replacement. Escape and Enter work in every dialog. Lists move with arrow keys. (DN-12, DK-03, DK-05)
5. **Clean launch, clean exits.** No white flash. External links leave the app. (DN-13, DN-14)
6. **The OS draws the frame.** Native title bar controls wherever the shell allows; custom frames state what they lose. Materials come from window effects, not CSS blur. (WC-01, WC-06, WC-08)
7. **The frame behaves.** Frameless windows drag, double-click, respect a minimum size, remember their place and follow the app theme. (WC-02, WC-03, WC-10, WC-11, WC-12, WC-14)
8. **Desktop density.** Desktop control heights and text sizes, system font, selection-led lists, no mobile rules. (DD-01–DD-07)
9. **Platform-correct input.** One modifier per platform, labels per platform, no shortcuts while typing, the Edit menu intact. (DK-01, DK-02, DK-06, NM-01)
10. **The app belongs to the OS.** One instance, work never lost on close or quit, OS surfaces used only in the background, nothing turned on without asking. (DI-01, DI-03, DI-07, DI-09, DI-10)
11. **Verified where it runs.** Every rule that can't be confirmed from code is listed with the OS it needs. A review that claims "fixed" for a Windows-only behavior without a Windows run is itself a finding.

## Escalate on sight

- `cursor-pointer` / `cursor: pointer` on buttons, rows or tabs
- `user-select: none` on `body` with no selectable content surfaces
- `decorations: false` in the base config used by every platform
- HTML minimize/maximize/close buttons on Windows with no mention of Snap Layouts
- `backdrop-filter: blur(...)` on large window regions
- `set_menu` / `Menu.new` replacing the app menu without Edit items
- `metaKey || ctrlKey` for the same shortcut
- `h-screen overflow-auto` inside a layout that already scrolls
- `<a href="https://…">` with no navigation guard in the shell
- `window` or `@tauri-apps/api` used at module top level in an SSG framework
- `alert(` / `confirm(` / `prompt(` anywhere in app code
- File drops with no document-level guard (a dropped file replaces the app)
- Context menu, reload or zoom guards gated on `import.meta.env.PROD` instead of the shell (Electron `app.isPackaged`, Tauri release build)
- `requestPermission()` for notifications at startup
- autostart `enable()` outside a settings toggle
- `relaunch()` or `install()` from an updater without a user action
- `additionalBrowserArgs` that replaces WebView2's default `--disable-features` list
