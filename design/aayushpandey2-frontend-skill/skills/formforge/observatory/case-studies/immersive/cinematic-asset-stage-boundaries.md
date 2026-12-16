---
id: FF-STUDY-0026
schema_version: 1
kind: study
title: Synthetic Human and separating asset preparation from choreography
summary: Plan the mesh and material handoff before authoring real-time movement, then give the static and motion versions independent acceptance criteria.
category: expressive
status: active
purposes:
- EXPERIENCE
- PERSUADE
ambition:
- EXPRESSIVE
source_url: https://lusion.co/projects/synthetic_human/
relations:
  INSPIRED_BY:
  - FF-SRC-0030
  COMPLEMENTS:
  - FF-TECH-0049
---

# Synthetic Human and separating asset preparation from choreography

Lusion identifies Houdini-based asset optimization, procedural animation and front-end production roles.

## Transfer

Bound the media stage so the caption can expand independently.

```css
.scene { color: #F1F4EA; background: #1F2826; }
.scene-media { overflow: clip; aspect-ratio: 16 / 9; background: #344842; }
.scene-media video { display: block; width: 100%; height: 100%; object-fit: contain; }
.scene figcaption { display: block; padding: 1rem; max-inline-size: 55ch; }
```

Lusion with Fantasy, publisher documentation. Campaign motion, measured optimizations and implementation internals unverified.

[FF-SRC-0030](../../sources/motion-space/lusion-human.md) · [FF-TECH-0049](../../../atlas/composition/cinematic-diagonal-split-hero.md)
