---
name: desktop-feel
description: Ask which desktop-feel skill fits your situation. A router over the skills in this repo for making web-built desktop apps feel native.
disable-model-invocation: true
---

# Desktop Feel

Before recommending a skill, read its SKILL.md: the summaries here are for orientation only. Then recommend **one** skill (or one short sequence) for the user's situation, say why in a sentence, and name the skill they'd reach for next. Don't list the whole map back.

## The main flow

1. **Build the shell right.**
   - **`/desktop-native`** — the floor for every app: cursor, selection, context menu, reload keys, scroll, focus, launch flash, external links. Start here on a new app.
   - **`/window-chrome`** — when the title bar, window frame, drag regions, materials or window size are involved.
   - **`/native-menus`** — app menu, Edit menu, context menus, tray.
   - **`/desktop-integration`** — single instance, deep links and opened files, unsaved changes on quit, badges, taskbar progress, drag out, notifications, launch at login, updates.
2. **Make it look like a desktop app.**
   - **`/desktop-density`** — when it "looks like a website": oversized controls, web fonts, card layouts.
   - **`/desktop-keyboard`** — shortcuts, focus, list navigation.
3. **Check it.**
   - **`/review-desktop-ui`** — strict review of the diff. Default to flagging.
   - **`/webview-quirks`** — when something works on one OS and not another.

## Upkeep

- **`/audit-desktop-feel`** — read-only survey of the whole codebase, written as prioritized plans another agent can execute.

## References underneath

- **`/platform-conventions`** — macOS / Windows / Linux differences other skills lean on.
- **`/webview-quirks`** — engine differences and rendering issues.

## Common situations

| You say | Reach for |
| --- | --- |
| "It feels like a website" | `/desktop-native`, then `/desktop-density` |
| "The whole window bounces when I scroll" | `/desktop-native` |
| "Right-click shows Reload" | `/desktop-native` |
| "I removed the title bar and can't drag the window" | `/window-chrome` |
| "The traffic lights don't line up with my toolbar" | `/window-chrome` |
| "Snap Layouts don't appear on my maximize button" | `/window-chrome` |
| "⌘C stopped working after I added a menu" | `/native-menus` |
| "Buttons are huge, it looks like a dashboard site" | `/desktop-density` |
| "Opening the app twice gives me two windows" | `/desktop-integration` |
| "Quitting lost my unsaved changes" | `/desktop-integration` |
| "How should updates work?" | `/desktop-integration` |
| "Shortcuts show Ctrl on my Mac" | `/desktop-keyboard` |
| "Blur is unusably slow on Linux" | `/webview-quirks` |
| "Where does Settings go on Windows?" | `/platform-conventions` |
| "Review this settings window" | `/review-desktop-ui` |
| "Survey the app and write plans I can hand off" | `/audit-desktop-feel` |

For motion, mobile web or general UI polish, these skills don't apply; say so and point to a motion or UI-polish skill if one is installed.
