# Audit procedure

## 1. Context

Record at the top of `desktop-feel-plans/README.md`:

- Shell and version: Tauri (`src-tauri/Cargo.toml`, `@tauri-apps/api`) or Electron (`electron` in `package.json`, the main-process entry).
- Framework and where global CSS and the root layout live (use [RECIPES.md](RECIPES.md)).
- Target OSes: Tauri `bundle.targets` and `tauri.<os>.conf.json`; electron-builder or Electron Forge targets. Rules for OSes the app doesn't ship to are skipped, and the index says which.
- Component library: shadcn (`components.json`), Radix, Base UI, other.
- Tauri capability files: `src-tauri/capabilities/*.json`. Electron: `contextIsolation`, `sandbox`, preload entry.
- Where the frontend runs: only inside the shell, or also in a plain browser (a web version, a dev server, a frontend served by a local daemon). This decides how guards are gated (desktop-native Hard Rule 3).
- How shell APIs will be checked: the installed package's type definitions (`node_modules/electron/electron.d.ts`, `@tauri-apps/api` types) and version. Every shell call a plan names is checked there or marked verify.

## 2. Scan

For each rule in [RULES.md](RULES.md), search for its detect pattern. Useful starting searches:

| Rules | Search |
| --- | --- |
| DN-01 | `cursor-pointer`, `cursor: pointer` |
| DN-03, DN-04 | `select-none`, `user-select`, `select-text` |
| DN-05 | `<img`, `draggable` |
| DN-06 | `contextmenu` |
| DN-07, DN-08 | `zoomHotkeysEnabled`, `browserAcceleratorKeys`, `keydown` |
| DN-09–DN-11 | `overflow`, `overscroll`, `h-screen`, `100vh`, `min-h-screen` |
| DN-12 | `:focus`, `outline-none`, `focus-visible` |
| DN-13 | `"visible"`, `backgroundColor`, `on_page_load`, `.show()` |
| DN-14 | `on_navigation`, `openUrl`, `href="http` |
| DN-17 | `color-scheme` |
| DN-18 | `onFocusChanged`, `hasFocus` |
| DN-20–DN-22 | `allowLinkPreview`, `scrollBarStyle`, `alert(`, `confirm(`, `prompt(` |
| DN-23 | `dragover`, `drop`, `dragDropEnabled`, `will-navigate`, `on_navigation` |
| WC-* | `decorations`, `shadow`, `titleBarStyle`, `trafficLightPosition`, `data-tauri-drag-region`, `startDragging`, `windowEffects`, `transparent`, `minWidth`, `window-state`, `setTheme` |
| DD-* | `h-9`, `h-10`, `text-base`, `font-family`, `rounded-xl`, `shadow`, `tabular-nums` |
| DK-* | `metaKey`, `ctrlKey`, `Ctrl+`, `⌘`, `global-shortcut` |
| NM-* | `set_menu`, `Menu.new`, `MenuBuilder`, `TrayIcon` |
| DI-* | `single-instance`, `deep-link`, `fileAssociations`, `onCloseRequested`, `setBadgeCount`, `setProgressBar`, `startDrag`, `requestPermission`, `autostart`, `updater`, `setTitle` |
| WQ-* | `blur(`, `backdrop-filter`, `dragDropEnabled`, `strictPort`, `src-tauri/target`, top-level `window.`, `additionalBrowserArgs`, `prefers-color-scheme` |

Absence is also a finding: no `color-scheme`, no `minWidth`, no navigation guard.

## 3. Confirm

Open each match. Drop false positives (a `cursor-pointer` on an external link is correct). Keep a finding only if you can name the file, line, rule and fix.

## 4. Group into plans

A plan is the unit one agent executes in one sitting: one area, related files, one verification pass. Prefer 4–10 plans. Note which plans depend on each other (one changes a size another one aligns to).

- **One area per plan.** If the plan title needs "and" more than once, or it covers rules from more than two skills, split it. No "polish" or "misc" plans that collect leftovers from different areas.
- **At most about 5 rules per plan.** More usually means two plans.
- Never mix "edit config" and "redesign layout" in one plan.
- Put a finding where its fix lives, not where its rule prefix is. A second-launch fix in the main process belongs with the other launch and quit work, not with window theming.

**Size is about the work, not the file count:**

| Size | Means |
| --- | --- |
| S | Declarative or local edits: CSS, config keys, removing items. No new state or messaging. |
| M | New behavior in one layer, or a small handshake between two (for example main process and renderer). |
| L | New flows across layers (async close or quit gates, IPC with timeouts, update UI), or a visual pass over every screen. |

A three-file change that adds an async quit gate and IPC is L, not S.

## 5. Order, then write

Order the plans with the Priority rules in SKILL.md, then number the files in that order. Don't renumber afterwards.

Use [PLAN-TEMPLATE.md](PLAN-TEMPLATE.md). A plan must be executable by an agent that has not seen this audit: exact files, exact changes, exact checks.

## 6. Index

`desktop-feel-plans/README.md` has these sections, in this order:

1. **Context** — the facts from step 1, plus where the rules came from and anything the skills don't cover (for example: "no ELECTRON.md, so Electron calls were checked against `electron.d.ts` 45.5 and are marked verify").
2. **Plans, in priority order** — a table: `# | Plan | Rules | Severity | Size | Verify on`. The Rules column lists the IDs; a finding with no matching rule says so.
3. **Dependencies** — which plans must land before or be re-checked after another.
4. **What passed** — rules that were checked and hold, each with the file and line that shows it. This is how the reader knows the audit looked, not just what it found.
5. **Could not assess without running the app** — per OS.
