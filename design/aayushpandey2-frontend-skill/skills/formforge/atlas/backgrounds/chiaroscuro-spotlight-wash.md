---
id: FF-TECH-0028
schema_version: 1
kind: technique
title: "Chiaroscuro spotlight wash"
summary: "An off-axis radial wash models gallery lighting behind a single framed subject."
category: backgrounds
entry_type: technique
taste_theme: "T06 Editorial Luxury"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "One photograph or object can carry the first view."
- "The photograph already has directional light."
avoid_when:
- "Two objects are meant to receive equal weight."
- "The brightest part would land under small live text."
parameters:
- 'Fixed: The focal highlight follows the object’s lighting direction.'
- 'Variable: Use a broad 40–60% dim penumbra and an espresso base.'
- 'Fallback: Render flat espresso behind one uncropped subject when the gradient is unavailable.'
responsive: "390px: shift the wash upward behind a 4:5 crop and put copy below. 1440px: place the origin off-center behind a wide frame and reserve a dark type column."
purposes: [PERSUADE, EXPERIENCE]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SECTION, SURFACE]
technical_complexity: simple
visual_complexity: moderate
source_url: https://linear.app/
relations:
  INSPIRED_BY:
  - FF-SRC-0002
---

# Chiaroscuro spotlight wash

## Mechanism

```css
.gallery-stage {
  --ground: #141110;
  --falloff: #3C3028;
  color: #F4E8D6;
  background-color: var(--ground);
  background-image: radial-gradient(ellipse at 62% 24%,
    var(--falloff) 0%, var(--ground) 74%);
  padding: clamp(1rem, 6vw, 5rem);
}
```

## Verify

Keep the title outside the brightest part of the wash.

## Sources

[FF-SRC-0002](../../observatory/sources/operations/linear-home.md)
