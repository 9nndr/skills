---
id: FF-TECH-0072
schema_version: 1
kind: technique
title: "Live node topology graph"
summary: "An understated dark node-and-edge diagram pairs current topology with a directly usable text summary."
category: objects
entry_type: pattern
taste_theme: "T05 Dark Telemetry"
status: active
compatibility: "Native HTML and CSS with optional local JavaScript."
select_when:
- "Operators need to see which relationships are currently active."
- "The node set is small enough to label with stable IDs."
avoid_when:
- "Dense graphs need constant animation to remain legible."
- "Edge color alone would identify an outage."
parameters:
- 'Fixed: Nodes and edges have named states and stable IDs.'
- 'Variable: Use 1px edges with a separate highlighted path and 4–6px node cores.'
- 'Fallback: Render an HTML list or table with the same connectivity and statuses.'
responsive: "390px: show the readable list first with a bounded static diagram. 1440px: place the SVG next to the list and keep labels outside dense crossings."
purposes: [OPERATE, INFORM, EXPLORE]
ambition: [RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT]
technical_complexity: moderate
visual_complexity: moderate
source_url: https://www.datawrapper.de/blog/10-ways-to-use-fewer-colors-in-your-data-visualizations
relations:
  USES_ASSET:
  - FF-AST-0003
  INSPIRED_BY:
  - FF-SRC-0040
---

# Live node topology graph

## Mechanism

```html
<figure>
  <svg viewBox="0 0 96 48" aria-hidden="true" style="background:#16232C">
    <path d="M13 24H78" stroke="#A4BDCB" stroke-width="2"/>
    <circle cx="15" cy="24" r="5" fill="#79E6CB"/>
    <circle cx="77" cy="24" r="5" fill="#79E6CB"/>
  </svg>
  <figcaption>Receiving is connected to verification. Both nodes are online.</figcaption>
</figure>
```

## Verify

Update the text adjacency summary with the diagram.

## Sources

[FF-SRC-0040](../../observatory/sources/computational-data/datawrapper.md) · [FF-AST-0003](../../assets/circuit-signal-trace/ASSET.md)
