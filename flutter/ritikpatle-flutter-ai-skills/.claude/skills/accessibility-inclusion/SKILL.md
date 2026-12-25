---
name: accessibility-inclusion
description: Making the app usable for everyone — screen-reader semantics, merged tap targets, 48 px targets, text scaling, contrast in every theme, reduced motion, multiple languages and scripts, low-end devices and slow networks. Use when building or reviewing any interactive widget, animation, or text-heavy screen.
---

# Accessibility and inclusion

## Screen readers

- Icon-only buttons get a tooltip or `Semantics(label:)` from the localizations.
- A row that acts as one action (icon + label) is one target: `MergeSemantics` +
  `Semantics(button: true)` + an opaque `GestureDetector` over the whole row.
- Constantly moving content (tickers, carousels) gets one static label and pauses while a screen
  reader is active (`MediaQuery.accessibleNavigationOf`).

## Touch, text, contrast

- Tap targets at least 48×48.
- Survive large text: let text wrap; scale down only short labels.
- Check contrast in every theme; never show state by colour alone.

## Motion

When `MediaQuery.disableAnimationsOf(context)` is true: stop loops, show the end state, keep
transitions short.

## Inclusion

- Every supported language everywhere, switchable at runtime; fonts that cover every script.
- Low-end phones and slow or metered data: cached content first, right-sized images, skeletons
  instead of spinners, no autoplay with sound (start muted, with a visible unmute button).

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
