---
name: onboarding
description: A first-time user flow — choosing a language, swipeable intro slides with a page indicator and a Get Started button, remembering completion, never returning to it with Back, and handing over to the main app and a first-run tour. Use when building or changing the first-launch experience, intro slides, or language selection.
---

# Onboarding

## Look first

Find the onboarding pages, the locale Cubit, the preferences flag that marks onboarding done, and
where the splash decides between onboarding and the main app.

## Flow

`Splash → language picker → interest picker (optional) → intro slides → main shell → first-run tour`

1. **Language picker** — one card per language, each name written in its own script. Selecting
   switches the app language immediately and saves it; **Continue** moves on.
2. **Interest picker (optional)** — top-level categories from the API as tiles (the API's image,
   else an icon chosen in code from the category's slug/name). Skip is always shown, and an empty
   or failed response moves on by itself. Continue saves the ids locally (with their language) and
   uploads them in the background; a failed upload stays pending and is retried at app start.
3. **Intro slides** — `PageView` + page indicator; Skip / Next; the last slide shows
   **Get Started**.
4. Saving the language (or an explicit "onboarding done" flag) makes the splash send returning
   users straight to the main app.
5. The main shell runs the first-run tour once.

## Rules

- Every move uses `pushReplacementNamed` — Back must never return to onboarding.
- Text from localizations; slides work in every language and in landscape on tablets.
- Reuse existing images or draw in code; new image files are new assets (patchable on Flutter
  3.50.2+ releases, see `shorebird-release`).
- No ViewModel needed if a page only uses the app-wide locale Cubit and a preference flag; a page
  that loads or saves data (the interest picker) gets its own.
- Await the language change before leaving the language page, so the next page's requests already
  use the chosen language (and its base URL, if the API is per language).
- An optional step must never block onboarding: no error screen, just move on.

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
