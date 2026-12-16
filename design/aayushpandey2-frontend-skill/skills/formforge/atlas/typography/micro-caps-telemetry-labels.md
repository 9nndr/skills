---
id: FF-TECH-0088
schema_version: 1
kind: technique
title: "Micro-caps telemetry labels"
summary: "Tracked monospace metadata sits above crisp tabular values in a dark telemetry system."
category: typography
entry_type: technique
taste_theme: "T05 Dark Telemetry"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "Short field names accompany scannable dynamic values."
- "The layout can expand when readers enlarge text."
avoid_when:
- "Long translations must remain uppercase on a single line."
- "The labels carry instructions that need body-text size."
parameters:
- 'Fixed: Each value has its unit and a visible label in reading order.'
- 'Variable: Use .75rem uppercase label text, .06em tracking and 1rem values.'
- 'Fallback: Use sentence-case labels and larger line boxes when wrapping or zoom requires it.'
responsive: "390px: stack each label and value with a row separator. 1440px: align labels across several readout columns above fixed-width values."
purposes: [OPERATE, INFORM]
ambition: [RESTRAINED]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: simple
visual_complexity: minimal
source_url: https://www.ibm.com/plex/
relations:
  INSPIRED_BY:
  - FF-SRC-0043
---

# Micro-caps telemetry labels

## Mechanism

```css
.module { --ground: #131B20; --label: #AFBFC6; --value: #E7F3F5; background: var(--ground); }
.module dt {
  color: var(--label);
  font: 600 .8rem/1.4 "IBM Plex Mono", ui-monospace, monospace;
  text-transform: uppercase; letter-spacing: .085em;
}
.module dd { color: var(--value); margin: .25rem 0; font: 600 1.8rem/1 "Space Grotesk", system-ui; }
.module dd { font-variant-numeric: tabular-nums; }
```

## Verify

Keep metadata readable at narrow widths and label changing figures.

## Sources

[FF-SRC-0043](../../observatory/sources/editorial-type/ibmplex.md)
