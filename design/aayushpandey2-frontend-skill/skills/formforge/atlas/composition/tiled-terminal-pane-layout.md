---
id: FF-TECH-0051
schema_version: 1
kind: technique
title: "Tiled terminal pane layout"
summary: "Fixed one-pixel rules tile a console viewport into a primary output pane, side tools and status footer."
category: composition
entry_type: pattern
taste_theme: "T08 Retro Terminal"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "Users switch between one main output and two auxiliary tools."
- "A fixed monospace grid helps compare command output."
avoid_when:
- "The layout requires independent two-dimensional scrolling in every pane."
- "A critical control exists only in a visually collapsed sidebar."
parameters:
- 'Fixed: The main output remains first among pane destinations.'
- 'Variable: Use 1px borders, a compact monospace rhythm and one labeled status footer.'
- 'Fallback: Stack labeled panes and keep side tools in native disclosures.'
responsive: "390px: stack the main pane and side disclosures. Leave status visible below. 1440px: use a three-track Grid frame and span the status bar across it."
purposes: [OPERATE, EXPLORE]
ambition: [RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SECTION, SURFACE]
technical_complexity: moderate
visual_complexity: moderate
source_url: https://www.w3.org/TR/css-grid-2/
relations:
  INSPIRED_BY:
  - FF-SRC-0082
---

# Tiled terminal pane layout

## Mechanism

```css
.console {
  min-block-size: 100svh; display: grid; gap: 1px;
  background: #53685E; color: #DDF8E4;
  grid-template-columns: minmax(0, 1fr);
}
.console > * { min-inline-size: 0; min-block-size: 0; background: #0F1B17; padding: .8rem; }
.console pre { overflow-x: auto; }
@media (min-width: 55rem) {
  .console { grid-template-columns: minmax(0, 1fr) minmax(15rem, 28%); grid-template-rows: 1fr auto; }
  .console footer { grid-column: 1 / -1; }
}
```

## Verify

Let terminal output scroll within its own bounded pane.

## Sources

[FF-SRC-0082](../../observatory/sources/editorial-type/w3c-grid-layout.md)
