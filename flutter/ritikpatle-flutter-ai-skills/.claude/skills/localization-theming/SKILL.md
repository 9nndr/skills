---
name: localization-theming
description: Text, languages, colours and fonts — ARB files with flutter_localizations and intl (gen-l10n), placeholders and plurals, switching language at runtime, a theme-aware colour palette (ThemeExtension + ColorScheme), light and dark themes, and bundled fonts per script. Use whenever adding user-facing text, a colour, a font style, or checking a screen in every theme and language.
---

# Localization and theming (flutter_localizations, intl)

## Look first

Open `l10n.yaml`, the ARB files, the theme folder (palette/colour constants, light and dark
themes) and the font constants. Use what's there.

## Text

- Every user-facing string lives in **every** ARB file and is read with
  `AppLocalizations.of(context)`. No string literals in widgets.
- Add a description (`@key`) in the main ARB file. Use placeholders (`byAuthor(author)`) and
  plurals — never build sentences by concatenation.
- Write natural translations, not word-for-word ones.
- Dates and numbers through `intl` with the current locale.
- Runtime language switching: a locale Cubit at the app root, saved in preferences; screens that
  must refetch content listen for locale changes.
- Run `flutter gen-l10n` (or rely on `generate: true`) after editing ARB files.

## Colour

- Raw colour values only in the theme folder. Widgets use the palette extension
  (`context.palette`) or `Theme.of(context).colorScheme`.
- No hardcoded `Colors.*` / `Color(0x…)` in widgets — they break one of the themes. Shadows use
  `colorScheme.shadow`.
- Check every screen in **light and dark**. Strong accent colours (e.g. red chips) often need a
  softer dark-mode variant in the palette.

## Fonts

Use the bundled families through font constants; pick a family that covers every script you
support. Style changes are code; a new font file is a new asset: an update to a font already in the release
can be patched, but a new family or weight needs a store release (`shorebird-release`).

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
