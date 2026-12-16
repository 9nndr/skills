# native-menus — Tauri v2

Checked against Tauri 2.x docs, 2026-11. Builder method names are **verify** items: confirm them against the installed `tauri` crate if the build fails.

## NM-01, NM-02 — app menu with Edit

Tauri sets a default menu on macOS. The moment you call `set_menu`, that default is gone, including Edit.

```rust
use tauri::menu::{AboutMetadata, MenuBuilder, MenuItemBuilder, SubmenuBuilder};

.setup(|app| {
    let settings = MenuItemBuilder::with_id("settings", "Settings…")
        .accelerator("CmdOrCtrl+,")
        .build(app)?;

    let app_menu = SubmenuBuilder::new(app, "App") // macOS shows the app name
        .about(Some(AboutMetadata::default()))
        .separator()
        .item(&settings)
        .separator()
        .services()
        .separator()
        .hide()
        .hide_others()
        .show_all()
        .separator()
        .quit()
        .build()?;

    let edit_menu = SubmenuBuilder::new(app, "Edit")
        .undo()
        .redo()
        .separator()
        .cut()
        .copy()
        .paste()
        .select_all()
        .build()?;

    let menu = MenuBuilder::new(app).items(&[&app_menu, &edit_menu]).build()?;
    app.set_menu(menu)?;

    app.on_menu_event(|app, event| {
        if event.id() == "settings" {
            // emit to the frontend or open the settings window
            let _ = tauri::Emitter::emit(app, "open-settings", ());
        }
    });
    Ok(())
})
```

If the app has unsaved state, replace `.quit()` with a custom Quit item that runs the unsaved-changes check first (`desktop-integration`, DI-03).

Build this menu for macOS only (`#[cfg(target_os = "macos")]`) unless Windows/Linux should show a menu bar too; on those platforms a menu bar is attached to each window.

## NM-03 — native context menu from the frontend

```ts
import { Menu, PredefinedMenuItem } from "@tauri-apps/api/menu"

async function showProjectMenu(project: Project) {
  const menu = await Menu.new({
    items: [
      { id: "rename", text: "Rename", action: () => rename(project) },
      { id: "duplicate", text: "Duplicate", action: () => duplicate(project) },
      await PredefinedMenuItem.new({ item: "Separator" }),
      { id: "delete", text: "Delete Project…", action: () => confirmDelete(project) }, // NM-04
    ],
  })
  await menu.popup()
}

element.addEventListener("contextmenu", (e) => {
  e.preventDefault()
  void showProjectMenu(project)
})
```

`core:default` includes the menu permissions; if `popup` is rejected, add `core:menu:default`.

## NM-06 — tray

Enable the `tray-icon` feature of the `tauri` crate.

```rust
use tauri::tray::TrayIconBuilder;

TrayIconBuilder::new()
    .icon(tauri::image::Image::from_bytes(include_bytes!("../icons/tray-template.png"))?)
    .icon_as_template(true) // macOS tints it for light/dark and highlight
    .build(app)?;
```

Ship a colored icon for Windows/Linux and the template icon for macOS.
