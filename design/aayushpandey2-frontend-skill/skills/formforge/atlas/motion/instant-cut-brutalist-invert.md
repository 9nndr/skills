---
id: FF-TECH-0063
schema_version: 1
kind: technique
title: "Instant-cut brutalist invert"
summary: "A complete ink and acid polarity swap gives poster actions a decisive press cue."
category: motion
entry_type: technique
taste_theme: "T04 Neo-Brutalist"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A large graphic control needs instant activation feedback."
- "Both foreground and backing pairs are verified."
avoid_when:
- "Repeated updates could strobe across a large screen area."
- "The swap would erase disabled or focus states."
parameters:
- 'Fixed: The control label and target remain the same.'
- 'Variable: Use a 0ms change or at most a 40ms local transition and swap both tokens.'
- 'Fallback: Use a single instant state change under reduced motion or forced colors.'
responsive: "390px: limit inversion to the button interior. 1440px: allow a larger local stamp face without changing nearby regions."
purposes: [PERSUADE, OPERATE]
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

# Instant-cut brutalist invert

## Mechanism

```css
.poster-action {
  --ink: #191919; --acid: #E7FF46;
  color: var(--ink); background: var(--acid);
  border: 2px solid var(--ink); min-block-size: 44px;
  transition: none;
}
.poster-action:active { color: var(--acid); background: var(--ink); }
.poster-action:focus-visible { outline: 3px solid var(--ink); outline-offset: 4px; }
```

## Verify

Use an instant polarity change with a stable focus ring.

## Sources

[FF-SRC-0074](../../observatory/sources/brand-objects/uiverse.md)
