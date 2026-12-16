---
id: FF-TECH-0009
schema_version: 1
kind: technique
title: Single accent with direct chart labels
summary: Highlight one evidence point while labels, values and position carry the full comparison.
category: color
entry_type: technique
taste_theme: "T01 Swiss"
status: active
compatibility: Fits simple comparisons with a clear editorial question. Use approved chart tokens and the existing data layer.
select_when:
- One series or observation supports the current claim and the rest provide context.
- Direct labels and a shared scale can make every value readable on its own.
avoid_when:
- Several series require equal emphasis or the priority changes without a corresponding textual cue.
- A color legend is the only way to identify values or a shared scale would misrepresent the comparison.
parameters:
- 'Fixed: Keep names, units, values, scale and limitation fixed.'
- 'Variable: Choose one measured emphasis hue and align direct labels with their marks.'
- 'Fallback: Use neutral marks with identical positions, values and caveat.'
responsive: "390px: place labels directly under or beside the chart without hover. 1440px: align the comparison and caveat to the editorial grid."
purposes: [INFORM, LEARN, OPERATE]
ambition: [PRESERVE, RESTRAINED]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION, SURFACE]
technical_complexity: simple
visual_complexity: moderate
source_url: https://www.datawrapper.de/blog/10-ways-to-use-fewer-colors-in-your-data-visualizations
relations:
  INSPIRED_BY:
  - FF-SRC-0040
  - FF-STUDY-0011
  - FF-STUDY-0031
  COMPLEMENTS:
  - FF-TECH-0010
---

# Single accent with direct chart labels

## Mechanism

```css
.chart { --ink: #172423; --ordinary: #CBD6D4; --focus: #217D70; color: var(--ink); }
.bar {
  display: grid; grid-template-columns: 10ch minmax(0, 1fr) 5ch; gap: .5rem;
  align-items: center; font-variant-numeric: tabular-nums;
}
.bar i { display: block; block-size: .7rem; inline-size: var(--value); background: var(--ordinary); }
.bar[data-focus] i { background: var(--focus); }
.bar strong { text-align: end; }
```

## Verify

Show the value and category on each bar in markup.

## Sources

[FF-SRC-0040](../../observatory/sources/computational-data/datawrapper.md) · [Metric continuity study](../../observatory/case-studies/computational/portable-metric-definition.md) · [Evidence narrative study](../../observatory/case-studies/editorial/claim-comparison-caveat.md) · [Semantic palette pairs](semantic-palette-pairs.md)
