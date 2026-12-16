---
id: FF-TECH-0107
schema_version: 1
kind: technique
title: "Quiet luxury gallery"
summary: "Chiaroscuro photography, sculptural serif type and deliberate negative space establish a measured gallery rhythm."
category: visual-languages
entry_type: pattern
taste_theme: "T06 Editorial Luxury"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "One object or image can own the first reading path."
- "Large unoccupied space helps distinguish adjacent chapters."
avoid_when:
- "Visitors need a dense comparison or instant triage."
- "Chapter transitions hide navigation or essential captions."
parameters:
- 'Fixed: The main artifact and next action remain visible without movement.'
- 'Variable: Use one dark plane, a directionally lit image and a measured serif scale.'
- 'Fallback: Use a complete still frame and a clear hierarchy when effects are unavailable or motion is reduced.'
responsive: "390px: stack framed plates and move the caption below each. 1440px: offset one large subject against a narrow reading column with clear empty space."
purposes: [PERSUADE, EXPERIENCE, INFORM]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SURFACE]
technical_complexity: simple
visual_complexity: moderate
source_url: https://www.bang-olufsen.com/en/us/speakers/beosound-level
relations:
  INSPIRED_BY:
  - FF-SRC-0021
---

# Quiet luxury gallery

## Mechanism

```css
.gallery {
  --base: #1A1614; --text: #FAF0DF; --rule: #BEA380;
  color: var(--text); background: var(--base);
  padding: clamp(1rem, 8vi, 7rem);
}
.gallery h1 { font: 520 clamp(2.6rem, 8vi, 7rem)/.95 "Bodoni Moda", Georgia, serif; font-optical-sizing: auto; }
.gallery figure { margin: 0; border-block-start: 1px solid var(--rule); }
.gallery p { font: 400 1rem/1.6 Manrope, system-ui; max-inline-size: 58ch; }
```

## Verify

Use one sculptural display face, a dark frame and a clear body measure.

## Sources

[FF-SRC-0021](../../observatory/sources/brand-objects/bno.md)
