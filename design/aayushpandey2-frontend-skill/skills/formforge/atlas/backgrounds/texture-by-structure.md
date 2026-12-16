---
id: FF-TECH-0017
schema_version: 1
kind: technique
title: Texture by structure
summary: Choose regions, soft variation or contours according to the message the surface must
  convey.
category: backgrounds
entry_type: technique
taste_theme: "T03 Archival Print"
status: active
compatibility: Adapt to approved project patterns and assets. Keep a text and native fallback.
select_when:
- A controlled field clarifies spatial structure or gives a nonessential surface a recognizable
  finish.
avoid_when:
- Texture impairs labels or the decoration costs more than its visual role warrants.
parameters:
- 'Fixed: Texture cannot obscure names, states or instructional content.'
- 'Variable: Tune seed, density, scale, boundary width, contrast and backing.'
- 'Fallback: Use plain cotton-toned CSS stock with the same content and hierarchy.'
responsive: "390px: keep texture to one outer strip. 1440px: broaden the stock margin around a solid text area."
purposes:
- EXPERIENCE
- INFORM
ambition:
- RESTRAINED
- EXPRESSIVE
intents:
- CREATE
- REDESIGN
- REFINE
- ADAPT
scope:
- COMPONENT
- SECTION
- SURFACE
technical_complexity: simple
visual_complexity: moderate
source_url: https://open-props.style/
relations:
  USES_ASSET:
  - FF-AST-0014
  INSPIRED_BY:
  - FF-STUDY-0029
  - FF-SRC-0077
  IMPLEMENTED_BY:
  - FF-REC-0005
---

# Texture by structure

## Mechanism

```css
.texture { --ink: #202A2B; --paper: #EBE9DF; min-block-size: 8rem; }
.texture[data-signal="regions"] {
  background: linear-gradient(90deg, #D8E6DE 42%, #B5CCC0 42% 65%, #7AA591 65%);
}
.texture[data-signal="wash"] { background: radial-gradient(at 22% 20%, #FFF6DF, #C4A98C); }
.texture[data-signal="contours"] {
  background: repeating-radial-gradient(ellipse at 10% 130%, #BCC8AF 0 15px, #506D5E 16px, #BCC8AF 17px);
}
.texture p { color: var(--ink); background: var(--paper); padding: 1rem; max-inline-size: 36ch; }
```

## Verify

Use one texture per panel and keep text on its own flat fill.

## Sources

[FF-STUDY-0029](../../observatory/case-studies/computational/procedural-field-selection.md) · [FF-REC-0005](../../laboratory/surface-study/RECIPE.md) · [FF-SRC-0077](../../observatory/sources/computational-data/open-props.md) · [FF-AST-0014](../../assets/topographic-contour-wave/ASSET.md)
