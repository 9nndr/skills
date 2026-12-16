---
id: FF-TECH-0094
schema_version: 1
kind: technique
title: "Hairline rule intersection ticks"
summary: "Sparse one-pixel crosshair ticks mark selected intersections of a real modular grid."
category: visual-effects
entry_type: technique
taste_theme: "T01 Swiss"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A diagram or specimen needs coordinate cues."
- "Two or three actual alignment points explain the composition."
avoid_when:
- "Every crossing would be labeled with ornamental marks."
- "Crosshairs resemble plotted values or interactive targets."
parameters:
- 'Fixed: Ticks sit on measured structural intersections.'
- 'Variable: Use two 8px hairlines per plus and a single accent at the primary point.'
- 'Fallback: Use plain divider lines where extra marks would clutter.'
responsive: "390px: keep one essential intersection cue beside the figure. 1440px: mark a few visible crossings across the full grid."
purposes: [INFORM, LEARN]
ambition: [RESTRAINED]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: simple
visual_complexity: moderate
source_url: https://grids.obys.agency/
relations:
  INSPIRED_BY:
  - FF-SRC-0001
---

# Hairline rule intersection ticks

## Mechanism

```css
.coordinates {
  --step: 40px; --mark: #576973; --ground: #F5F7F5;
  background-color: var(--ground);
  display: grid; gap: var(--step);
  background: var(--ground); color: #27343B;
}
.coordinates > h2 { position: relative; border-block-start: 1px solid var(--mark); }
.coordinates > h2::before {
  content: ""; position: absolute; inset: -4px auto auto 0; inline-size: 7px; block-size: 7px;
  background: linear-gradient(var(--mark), var(--mark)) center / 7px 1px no-repeat,
    linear-gradient(var(--mark), var(--mark)) center / 1px 7px no-repeat;
}
```

## Verify

Tie intersection marks to the repeating layout module and keep them decorative.

## Sources

[FF-SRC-0001](../../observatory/sources/editorial-type/obys-grids.md)
