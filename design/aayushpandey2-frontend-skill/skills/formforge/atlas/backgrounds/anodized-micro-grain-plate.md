---
id: FF-TECH-0025
schema_version: 1
kind: technique
title: "Anodized micro-grain plate"
summary: "Subtle anisotropic SVG noise gives a flat instrument chassis the finish of brushed metal."
category: backgrounds
entry_type: technique
taste_theme: "T02 Industrial"
status: active
compatibility: "Use static CSS and a local SVG filter."
select_when:
- "A matte faceplate needs separation from knobs."
- "The illustration uses one consistent machining direction."
avoid_when:
- "Fine texture would reduce small-label clarity."
- "Several live surfaces would need independent grain."
parameters:
- 'Fixed: Control legends sit on an opaque chassis.'
- 'Variable: Use 3–6% grain opacity and a 4:1 vertical-to-horizontal frequency ratio.'
- 'Fallback: Use flat neutral aluminum in forced colors or without SVG filters.'
responsive: "390px: crop the same grain around a single-column control stack. 1440px: share one grain direction across the split readout and control bay."
purposes: [OPERATE, EXPERIENCE]
ambition: [RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SECTION, SURFACE]
technical_complexity: moderate
visual_complexity: moderate
source_url: https://www.fffuel.co/
relations:
  USES_ASSET:
  - FF-AST-0010
  INSPIRED_BY:
  - FF-SRC-0076
---

# Anodized micro-grain plate

## Mechanism

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 96">
  <defs>
    <filter id="grain">
      <feTurbulence type="fractalNoise" baseFrequency=".09 .36" numOctaves="2" seed="7"/>
    </filter>
  </defs>
  <rect width="320" height="96" fill="#BBC2C7"/>
  <rect width="320" height="96" filter="url(#grain)" opacity=".05"/>
</svg>
```

## Verify

Keep the grain low-opacity and compare it at native size.

## Sources

[FF-SRC-0076](../../observatory/sources/rights-materials/fffuel.md) · [FF-AST-0010](../../assets/anodized-shimmer-grain/ASSET.md)
