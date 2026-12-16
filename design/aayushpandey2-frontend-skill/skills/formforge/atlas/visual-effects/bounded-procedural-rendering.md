---
id: FF-TECH-0023
schema_version: 1
kind: technique
title: Bounded procedural rendering
summary: Compare a seeded still, CPU drawing and GPU drawing before introducing a live effect.
category: visual-effects
entry_type: technique
taste_theme: "T05 Dark Telemetry"
status: active
compatibility: Adapt to approved project patterns and assets. Keep a text and native fallback.
select_when:
- The field needs controlled variation or user-selected parameters that a fixed background cannot
  express.
avoid_when:
- The visual is static decoration and an existing image, gradient or native effect achieves
  the same job.
parameters:
- 'Fixed: Keep live labels, state and actions independent of any procedural effect.'
- 'Variable: Choose seed, field function, draw triggers, resolution and measured renderer.'
- 'Fallback: Use a seeded still or optional static CSS and omit persistent motion.'
responsive: "390px: use a seeded still or a bounded graphic slot. 1440px: allow one profiled effect inside a fixed-size stage without moving labels."
purposes:
- EXPERIENCE
- LEARN
- EXPLORE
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
technical_complexity: moderate
visual_complexity: moderate
source_url: https://p5js.org/reference/p5/noise/
relations:
  INSPIRED_BY:
  - FF-STUDY-0029
  - FF-STUDY-0025
  - FF-STUDY-0026
  - FF-SRC-0037
---

# Bounded procedural rendering

## Mechanism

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

## Verify

Render a seeded still first and compare live drawing only if the user needs it.

## Sources

[FF-SRC-0037](../../observatory/sources/computational-data/p5.md) · [FF-STUDY-0029](../../observatory/case-studies/computational/procedural-field-selection.md) · [FF-STUDY-0025](../../observatory/case-studies/immersive/branching-structures-and-fallback.md) · [FF-STUDY-0026](../../observatory/case-studies/immersive/cinematic-asset-stage-boundaries.md)
