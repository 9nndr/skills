---
id: FF-SRC-0040
schema_version: 1
kind: source
title: Datawrapper’s selective chart color guide
summary: The guide shows examples where an annotation and one highlighted series guide attention, while position or grouping preserves remaining distinctions.
category: publication
status: active
url: https://www.datawrapper.de/blog/10-ways-to-use-fewer-colors-in-your-data-visualizations
creator: Datawrapper
purposes:
- INFORM
- OPERATE
ambition:
- PRESERVE
- RESTRAINED
topics:
- color
- data-visualization
- annotation
accessed_on: '2026-12-03'
license: Article graphics and cited third-party charts are reference only. No sampled tokens were collected.
redistribution: REFERENCE_ONLY
---

# Datawrapper’s selective chart color guide

## Formforge example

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

[Original resource](https://www.datawrapper.de/blog/10-ways-to-use-fewer-colors-in-your-data-visualizations) · [FF-TECH-0009](../../../atlas/color/selective-chart-accent.md)
