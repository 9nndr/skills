---
id: FF-TECH-0073
schema_version: 1
kind: technique
title: "Sculptural framed still life"
summary: "An editorial mat and sparse caption give a single sculptural object gallery weight."
category: objects
entry_type: pattern
taste_theme: "T06 Editorial Luxury"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "One approved photograph or original emblem can carry the story."
- "The object has a confident silhouette and directional light."
avoid_when:
- "A group of objects needs equal-weight technical comparison."
- "Crops would remove the features named by the caption."
parameters:
- 'Fixed: Keep the silhouette and key attachment points intact.'
- 'Variable: Use a 4:5 portrait mat, generous dark margins and a narrow serif caption.'
- 'Fallback: Render a complete still frame and caption with ordinary HTML if masking is unavailable.'
responsive: "390px: use a centered 4:5 image and a caption below in natural flow. 1440px: off-center the framed object and align the caption with a nearby editorial edge."
purposes: [PERSUADE, EXPERIENCE, INFORM]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT]
technical_complexity: simple
visual_complexity: moderate
source_url: https://www.bang-olufsen.com/en/us/speakers/beosound-level
relations:
  INSPIRED_BY:
  - FF-SRC-0021
---

# Sculptural framed still life

## Mechanism

```css
.still { margin: 0; background: #EEE2CF; color: #28221C; padding: clamp(.8rem, 4vw, 2.5rem); }
.still img {
  display: block; width: 100%; block-size: auto;
  aspect-ratio: 4 / 3;
  object-fit: contain;
  background: #262420;
}
.still figcaption { margin-block-start: .75rem; max-inline-size: 50ch; }
```

## Verify

Use the matte frame to bound the object and keep its caption outside the photo.

## Sources

[FF-SRC-0021](../../observatory/sources/brand-objects/bno.md)
