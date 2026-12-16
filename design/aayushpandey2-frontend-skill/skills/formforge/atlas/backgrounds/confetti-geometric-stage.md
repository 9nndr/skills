---
id: FF-TECH-0032
schema_version: 1
kind: technique
title: "Confetti geometric stage"
summary: "An irregular pattern of candy-colored circles and wedges surrounds opaque content islands."
category: backgrounds
entry_type: technique
taste_theme: "T10 Kinetic Campaign"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A launch or playful demo has one dominant action."
- "Brand marks tolerate a small repeating motif family."
avoid_when:
- "The same tiles would surround many competing calls to action."
- "The design needs live text on the pattern itself."
parameters:
- 'Fixed: Each island keeps its opaque base and margin.'
- 'Variable: Use three primitive shapes in a 96px tile with at least a 24px quiet edge.'
- 'Fallback: Keep the islands and frame on a single flat field in forced colors.'
responsive: "390px: show one cropped motif cluster and stack the islands. 1440px: repeat the tile around a centered content group with a quiet gutter."
purposes: [PERSUADE, EXPERIENCE]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SECTION, SURFACE]
technical_complexity: simple
visual_complexity: moderate
source_url: https://magicui.design/
relations:
  INSPIRED_BY:
  - FF-SRC-0072
---

# Confetti geometric stage

## Mechanism

```css
.campaign {
  --paper: #FFF6E6;
  background:
    radial-gradient(circle at 22px 30px, #F68ABD 0 5px, transparent 6px) 0 0 / 103px 79px,
    radial-gradient(circle at 54px 14px, #3E57D9 0 3px, transparent 4px) 0 0 / 83px 93px,
    conic-gradient(from 35deg at 88% 76%, #F5B82E 0 55deg, transparent 56deg) 0 0 / 127px 97px,
    var(--paper);
}
.campaign article { background: var(--paper); color: #251726; padding: 1rem; }
```

## Verify

Give article content an opaque island.

## Sources

[FF-SRC-0072](../../observatory/sources/brand-objects/magic-ui.md)
