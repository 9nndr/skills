---
id: FF-TECH-0047
schema_version: 1
kind: technique
title: "Liquid glass floating dock"
summary: "A floating pill groups persistent navigation behind a frosted rim and a steady control plane."
category: components
entry_type: component
taste_theme: "T09 Spatial Glass"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A handful of destinations need quick reach over a spatial canvas."
- "The backdrop is constrained enough to test glass contrast."
avoid_when:
- "A persistent overlay would cover focused content."
- "Long labels cannot fit within the dock."
parameters:
- 'Fixed: Controls retain target geometry and a solid focus ring.'
- 'Variable: Use one localized blur, a 1px specular top edge and at most 8% inner-icon magnification.'
- 'Fallback: Use an opaque matte dock and remove magnification under reduced motion.'
responsive: "390px: use a bottom dock with safe-area padding or an in-flow nav if it would occlude content. 1440px: float the dock over one edge and reserve space for focused content around it."
purposes: [OPERATE, EXPLORE, EXPERIENCE]
ambition: [EXPRESSIVE, EXPERIMENTAL]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT]
technical_complexity: moderate
visual_complexity: rich
source_url: https://coss.com/ui
relations:
  INSPIRED_BY:
  - FF-SRC-0073
---

# Liquid glass floating dock

## Mechanism

```html
<nav class="dock" aria-label="Workspace">
  <a href="/map" aria-current="page">Map</a>
  <a href="/layers">Layers</a>
</nav>
<style>
.dock { display: flex; gap: .4rem; width: fit-content; padding: .35rem;
  color: #16232D; background: #F1F6FD; border: 1px solid #66798B; border-radius: 99rem; }
.dock a { color: inherit; padding: .65rem; }
.dock [aria-current] { text-decoration-thickness: .18em; }
@supports (backdrop-filter: blur(8px)) { .dock { background: #F1F6FDEC; backdrop-filter: blur(8px); } }
</style>
```

## Verify

Keep the dock outside any horizontally clipped artwork.

## Sources

[FF-SRC-0073](../../observatory/sources/operations/origin-ui.md)
