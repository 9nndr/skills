---
id: FF-TECH-0036
schema_version: 1
kind: technique
title: "Nocturne and champagne palette"
summary: "Alabaster typography and champagne hairlines organize deep espresso or obsidian."
category: color
entry_type: technique
taste_theme: "T06 Editorial Luxury"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "An editorial gallery uses dark photography and sculptural type."
- "The surface needs one quiet divider accent."
avoid_when:
- "Foil-like highlights would compete with a bright subject."
- "Operational warnings rely on the same gold hue."
parameters:
- 'Fixed: Alabaster type remains paired with a stable dark panel.'
- 'Variable: Use espresso for the frame, charcoal for the inset and champagne for one thin rule.'
- 'Fallback: Use a single dark base with a solid light border when the treatment cannot render.'
responsive: "390px: stack content on the frame color and keep one rule above details. 1440px: use the inset only as a separate gallery plane."
purposes: [PERSUADE, EXPERIENCE]
ambition: [RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SURFACE]
technical_complexity: simple
visual_complexity: moderate
source_url: https://oklch.com/
relations:
  INSPIRED_BY:
  - FF-SRC-0081
---

# Nocturne and champagne palette

## Mechanism

```css
.nocturne {
  --base: #181413; --ivory: #F7EDDB; --champagne: #C6AA83;
  color: var(--ivory);
  background: var(--base);
  padding: clamp(1rem, 5vw, 4rem);
}
.nocturne h2 { border-block-end: 1px solid var(--champagne); }
.nocturne a { color: var(--champagne); }
.nocturne a:focus-visible { outline: 2px solid var(--champagne); outline-offset: 3px; }
```

## Verify

Keep the champagne hairline for dividers and visible focus.

## Sources

[FF-SRC-0081](../../observatory/sources/computational-data/oklch-picker.md)
