---
id: FF-TECH-0056
schema_version: 1
kind: technique
title: "Hard ink offset slab"
summary: "A hard offset shadow makes an acid slab appear printed and collapse instantly on press."
category: materials
entry_type: technique
taste_theme: "T04 Neo-Brutalist"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A poster-inspired action needs a large tactile state change."
- "The composition can reserve room for a stable offset."
avoid_when:
- "Dense adjoining controls would overlap the shadows."
- "The material is expected to feel soft or elevated."
parameters:
- 'Fixed: Keep a full-size hit target and a distinct focus outline.'
- 'Variable: Use a 4px × 4px shadow with zero blur and spread over an acid fill.'
- 'Fallback: Remove the shadow and preserve a strong solid border in forced colors.'
responsive: "390px: leave a 6px perimeter for the collapsed shadow to clear neighboring items. 1440px: align the offsets along one intentionally exposed slab edge."
purposes: [PERSUADE, OPERATE, EXPERIENCE]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: simple
visual_complexity: moderate
source_url: https://uiverse.io/
relations:
  INSPIRED_BY:
  - FF-SRC-0074
---

# Hard ink offset slab

## Mechanism

```css
.ink-slab {
  --ink: #181817; --acid: #E6FC46;
  min-block-size: 44px; padding: .4rem 1rem;
  color: var(--ink); background: var(--acid);
  border: 2px solid currentColor;
  box-shadow: 5px 5px currentColor;
}
.ink-slab:active { box-shadow: 1px 1px currentColor; }
.ink-slab:focus-visible { outline: 2px solid currentColor; outline-offset: 6px; }
```

## Verify

Give the press state a smaller static shadow and keep the button in place.

## Sources

[FF-SRC-0074](../../observatory/sources/brand-objects/uiverse.md)
