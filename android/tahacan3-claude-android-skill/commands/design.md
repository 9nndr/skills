---
description: Decide the look of an Android app (color, type, shape, icon, screen states) and apply it to the starter theme
argument-hint: "[feeling or brand, e.g. calm and trustworthy]"
---

Choose and apply the visual design of an Android app. Load the `android` skill first and follow
`${CLAUDE_PLUGIN_ROOT}/skills/android/references/design.md`.

The feeling or brand so far: $ARGUMENTS

1. Read `PLAN.md` and `CLAUDE.md` if they exist for the audience and any brand color. Ask the missing items in one
   message with a default for each (feeling, seed color, font, light/dark).
2. Propose the decisions in the reference's table (color, type, shape, spacing, icon) in a few lines and wait for
   the user's changes. Do not invent a brand story.
3. Apply them: the schemes in `ui/theme/Theme.kt`, the icon files, and screens that use roles instead of literal
   colors. Add the decisions to `CLAUDE.md` so later screens follow them.
4. Check on the emulator in light and dark theme and at font scale 1.3 and 2.0, then review against the checklist
   at the end of section 7 and fix what fails.

Do not commit or push without the user's OK.
