---
id: FF-TECH-0035
schema_version: 1
kind: technique
title: "Acid contrast duotone"
summary: "A pure ink-and-paper structure reserves one electrified block for the primary message."
category: color
entry_type: technique
taste_theme: "T04 Neo-Brutalist"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A poster contains one primary instruction or deadline."
- "Heavy rules and large display text fit the content."
avoid_when:
- "Acid would be reused as three unrelated statuses."
- "A pale logo must sit on the acid field."
parameters:
- 'Fixed: The acid block always uses tested ink text.'
- 'Variable: Use black, white and a single electric lime or yellow.'
- 'Fallback: Use Canvas, CanvasText and Highlight in forced colors.'
responsive: "390px: place one acid block after the headline and before the detail. 1440px: let the acid field occupy one asymmetric grid track."
purposes: [PERSUADE, INFORM]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SURFACE]
technical_complexity: simple
visual_complexity: moderate
source_url: https://oklch.com/
relations:
  INSPIRED_BY:
  - FF-SRC-0081
---

# Acid contrast duotone

## Mechanism

```css
.poster { --ink: #151515; --stock: #FFFDF5; --acid: #E4FA36; }
.poster { color: var(--ink); background: var(--stock); }
.poster .lead {
  color: var(--ink); background: var(--acid);
  border: 2px solid currentColor; padding: 1rem;
}
.poster a:focus-visible { outline: 3px solid currentColor; outline-offset: 3px; }
@media (forced-colors: active) {
  .poster .lead { color: CanvasText; background: Canvas; }
}
```

## Verify

Use the acid field for the primary message and preserve outlines in forced colors.

## Sources

[FF-SRC-0081](../../observatory/sources/computational-data/oklch-picker.md)
