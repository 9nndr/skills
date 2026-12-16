---
id: FF-TECH-0049
schema_version: 1
kind: technique
title: "Cinematic diagonal split hero"
summary: "An asymmetric matte diagonal joins a sculptural headline to one directionally lit photograph."
category: composition
entry_type: pattern
taste_theme: "T06 Editorial Luxury"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "The subject can survive a predictable edge crop."
- "The page has one editorial headline and one action."
avoid_when:
- "The diagonal would slice a face, caption or focus ring."
- "A centered or equally weighted reading order is required."
parameters:
- 'Fixed: Text and actions stay outside the clipped layer.'
- 'Variable: Use a 5:7 split, one 12–18° seam and a dark headline panel.'
- 'Fallback: Use an intact rectangular image without clip-path or on narrow screens.'
responsive: "390px: place the headline and action before an unmasked 4:5 frame. 1440px: use the 5:7 split and clip only the media toward the copy edge."
purposes: [PERSUADE, EXPERIENCE]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SECTION, SURFACE]
technical_complexity: simple
visual_complexity: moderate
source_url: https://www.w3.org/TR/css-masking-1/
relations:
  INSPIRED_BY:
  - FF-SRC-0083
---

# Cinematic diagonal split hero

## Mechanism

```css
.hero { display: grid; background: #1F211D; color: #F8F1E0; }
.hero-copy { padding: clamp(1rem, 5vi, 4rem); }
.hero img { display: block; inline-size: 100%; block-size: 100%; object-fit: cover; }
.hero-media { min-inline-size: 0; aspect-ratio: 4 / 3; }
@media (min-width: 48rem) {
  .hero { grid-template-columns: minmax(0, 5fr) minmax(0, 6fr); }
  .hero-media { aspect-ratio: auto; clip-path: polygon(15% 0, 100% 0, 100% 100%, 0 100%); }
}
```

## Verify

Clip the visual only and keep the headline and link in normal flow.

The subject crosses the cut → move the crop's object position or use a square seam.

## Sources

[FF-REC-0012](../../laboratory/diagonal-split-hero/RECIPE.md) · [Resn’s launch-stage case study](https://assets.awwwards.com/awards/gallery/2020/10/resn-vanmoof.pdf) · [FF-SRC-0083](../../observatory/sources/motion-space/w3c-css-masking.md)
