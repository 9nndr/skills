---
id: FF-TECH-0098
schema_version: 1
kind: technique
title: "Vignette focus spotlight"
summary: "A quiet edge-darkening scrim guides attention toward one gallery artifact without tinting labels."
category: visual-effects
entry_type: technique
taste_theme: "T06 Editorial Luxury"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "An image has one clear focal area."
- "The surrounding frame is allowed to fall into shadow."
avoid_when:
- "The edges contain evidence or comparable features."
- "A vignette would be applied to multiple competing cards."
parameters:
- 'Fixed: Essential image detail and caption remain visible.'
- 'Variable: Use a 55–75% clear center and a gradual low-chroma edge falloff.'
- 'Fallback: Remove the vignette and use a complete framed still with no masks.'
responsive: "390px: use a shallow vignette following the safer crop center. 1440px: align a wide radial scrim to the object’s actual focal point."
purposes: [PERSUADE, EXPERIENCE]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: simple
visual_complexity: moderate
source_url: https://bg.ibelick.com/
relations:
  INSPIRED_BY:
  - FF-SRC-0075
---

# Vignette focus spotlight

## Mechanism

```css
.exhibit { --dark: #151217; --label: #F8F0E4; }
.exhibit-media { position: relative; background: var(--dark); }
.exhibit-media img { display: block; inline-size: 100%; }
.exhibit-media::after {
  content: ""; position: absolute; inset: 0; pointer-events: none;
  background: radial-gradient(ellipse at 52% 43%, transparent 44%, #151217C9 100%);
}
.exhibit figcaption { color: var(--label); background: var(--dark); padding: .65rem; }
```

## Verify

Put the vignette over media and keep the caption on an opaque layer.

## Sources

[FF-SRC-0075](../../observatory/sources/computational-data/bg-ibelick.md)
