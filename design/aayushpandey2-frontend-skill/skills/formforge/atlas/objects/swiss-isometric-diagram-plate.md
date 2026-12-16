---
id: FF-TECH-0070
schema_version: 1
kind: technique
title: "Swiss isometric diagram plate"
summary: "A precise isometric SVG schematic pairs disciplined callout leaders with a numbered text key."
category: objects
entry_type: pattern
taste_theme: "T01 Swiss"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "An object has stable parts readers need to locate."
- "One projection can explain the mechanism without rotated views."
avoid_when:
- "Labels would crowd the graphic when translated."
- "A stylized projection would be mistaken for measured CAD."
parameters:
- 'Fixed: Each callout has a unique matching item in the HTML key.'
- 'Variable: Use 1.5px lines, one cobalt datum and 30° projection axes.'
- 'Fallback: Keep the complete key and an uncluttered vector silhouette at narrow widths or in print.'
responsive: "390px: place the key under the image and show number markers only. 1440px: place the key beside the plate on aligned baseline tracks."
purposes: [INFORM, LEARN]
ambition: [RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT]
technical_complexity: simple
visual_complexity: moderate
source_url: https://access.posterhouse.org/exhibition/swiss-grid-2/
relations:
  INSPIRED_BY:
  - FF-SRC-0047
---

# Swiss isometric diagram plate

## Mechanism

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 76" role="img" aria-label="Isometric valve housing, with port 1 marked on top">
  <g stroke="#243541" stroke-width="1.2" stroke-linejoin="round">
    <path d="m14 27 30-17 30 17-30 17Z" fill="#DCE9EC"/>
    <path d="M14 27v25l30 17V44Z" fill="#B5C8CF"/>
    <path d="m44 44 30-17v25L44 69Z" fill="#95B8BF"/>
    <path d="m47 28 26-15h18" fill="none"/>
  </g>
  <text x="95" y="17" font-size="11" fill="#243541">1</text>
</svg>
```

## Verify

Put the callout's part name in a text key below the drawing.

## Sources

[FF-SRC-0047](../../observatory/sources/editorial-type/posterhouse.md)
