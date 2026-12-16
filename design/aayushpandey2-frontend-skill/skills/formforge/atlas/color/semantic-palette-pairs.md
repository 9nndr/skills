---
id: FF-TECH-0010
schema_version: 1
kind: technique
title: Semantic palette pairs across themes
summary: Define foreground and adjacent-surface pairs for each role before applying light or dark palette values.
category: color
entry_type: technique
taste_theme: "T05 Dark Telemetry"
status: active
compatibility: Reuse the host token and theme contracts. Works with CSS variables or equivalent semantic aliases.
select_when:
- The same content and controls need to retain their hierarchy across palettes.
- Text and interactive cues appear over independently themed surfaces.
avoid_when:
- A fixed identity palette and surface already meet the brief and no additional theme is needed.
- Color variants introduce a different semantic interpretation of an existing action, state or measure.
parameters:
- 'Fixed: Keep the semantic foreground and adjacent-surface role for every state.'
- 'Variable: Evaluate every real pair of text, boundaries, focus and chart marks across renderings.'
- 'Fallback: Use system colors and retain visible names and outlines in forced colors.'
responsive: "390px: keep readouts on the same solid tier while stacking. 1440px: separate rails and content with a neutral hairline."
purposes: [INFORM, PERSUADE, OPERATE, EXPERIENCE]
ambition: [PRESERVE, RESTRAINED]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SURFACE, SYSTEM, MULTI_SURFACE]
technical_complexity: simple
visual_complexity: moderate
source_url: https://open-props.style/
relations:
  COMPLEMENTS:
  - FF-TECH-0007
  - FF-TECH-0008
  - FF-TECH-0009
  INSPIRED_BY:
  - FF-SRC-0077
---

# Semantic palette pairs across themes

## Mechanism

```css
:root {
  --canvas: #F4F7F8; --panel: #FFFFFF;
  --text: #19272C; --focus: #1B54A8;
}
[data-theme="dark"] {
  --canvas: #111A20; --panel: #1E2A31;
  --text: #F0F5F8; --focus: #8BC5FF;
}
body { background: var(--canvas); color: var(--text); }
article { background: var(--panel); }
:focus-visible { outline: 2px solid var(--focus); outline-offset: 3px; }
```

## Verify

Check text and focus against both surface roles under each theme.

## Sources

[Color reference](../../references/color-and-surfaces.md) · [FF-SRC-0077](../../observatory/sources/computational-data/open-props.md)
