---
id: FF-STUDY-0029
schema_version: 1
kind: study
title: Cellular distance and coherent noise as different surface structures
summary: Choose nearest-feature fields for readable regions and coherent noise for continuous variation; test a seeded still before a runtime field.
category: expressive
status: active
purposes:
- LEARN
- EXPERIENCE
ambition:
- EXPRESSIVE
source_url: https://thebookofshaders.com/12/
relations:
  INSPIRED_BY:
  - FF-SRC-0036
  - FF-SRC-0037
  COMPLEMENTS:
  - FF-TECH-0023
---

# Cellular distance and coherent noise as different surface structures

The tutorial explains nearest-feature distance fields, whereas the p5.js reference describes coherence of nearby noise inputs.

## Transfer

Render a seeded still first and compare live drawing only if the user needs it.

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 120" aria-hidden="true">
  <defs><filter id="still-noise">
    <feTurbulence type="fractalNoise" baseFrequency=".21 .09" numOctaves="2" seed="17"/>
  </filter></defs>
  <rect width="360" height="120" fill="#21372F"/>
  <rect x="12" y="12" width="336" height="96" filter="url(#still-noise)" opacity=".17"/>
  <path d="M12 108 110 50 180 78 259 40 348 76" fill="none" stroke="#C6E5D4"/>
</svg>
```

The Book of Shaders and p5.js primary tutorials. Original constructions are proposed and shader output was not benchmarked.

[FF-SRC-0036](../../sources/computational-data/shaderbook.md) · [FF-SRC-0037](../../sources/computational-data/p5.md) · [FF-TECH-0023](../../../atlas/visual-effects/bounded-procedural-rendering.md)
