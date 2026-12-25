---
name: search
description: A search screen — an initial unfiltered list, debounced search-as-you-type, filter chips, loading/empty/error states, keyboard handling, and opening results. Use when building or changing search behaviour, filters, or the search screen.
---

# Search

## Look first

Find the search ViewModel, its use case, and the shared chip and card widgets.

## Behaviour

- On open: load the unfiltered list immediately (no debounce).
- Typing: restart a debounce timer (~300 ms) on every keystroke; search only when it fires. Cancel
  the timer on close.
- Ignore stale results: if an older request finishes after a newer one, drop it. General rules for
  this and other duplicate/rapid-fire calls: `repeated-api-calls`.
- Filter chips narrow the query; changing a chip searches at once.
- States: loading, results, empty ("no results for …"), error with retry.
- Tapping outside the field closes the keyboard; results scroll under floating bars.
- Results open the detail page or a list page.

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](../../../LICENSE).
