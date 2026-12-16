---
id: FF-STUDY-0019
schema_version: 1
kind: study
title: Snøhetta’s Aesop interior and material-derived hierarchy
summary: Use a repeated matte frame and one reflective focal structure to give a material-led experience direction and a destination.
category: expressive
status: active
purposes:
- EXPERIENCE
- PERSUADE
ambition:
- EXPRESSIVE
source_url: https://www.snohetta.com/projects/aesop-duke-of-york-square
relations:
  INSPIRED_BY:
  - FF-SRC-0022
  COMPLEMENTS:
  - FF-TECH-0016
---

# Snøhetta’s Aesop interior and material-derived hierarchy

Arches organize the physical store around an existing column and a polished circular sink.

## Transfer

Let one reflection emerge from the material boundary.

```css
.housing { --frame: #20241E; --glint: #A8A18A; padding: 1rem; background: var(--frame); }
.housing .aperture {
  aspect-ratio: 5 / 3; border: 1px solid #716454;
  background: radial-gradient(ellipse at 32% 21%, var(--glint), #38342B 55%, #20241E 78%);
}
.housing figcaption { margin-block-start: 1rem; color: #F5F0E4; }
```

Physical interior documented by Snøhetta, observed through published photography. Aesop website design outside scope.

[FF-SRC-0022](../../sources/brand-objects/snohetta.md) · [FF-TECH-0016](../../../atlas/materials/matte-frame-and-focal-light.md)
