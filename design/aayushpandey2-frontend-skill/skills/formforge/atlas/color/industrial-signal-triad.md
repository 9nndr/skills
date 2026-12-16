---
id: FF-TECH-0033
schema_version: 1
kind: technique
title: "Industrial signal triad"
summary: "Three hardware signal colors identify armed, verified and caution states on neutral aluminum."
category: color
entry_type: technique
taste_theme: "T02 Industrial"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A chassis already labels its operating states."
- "Users need to tell a ready control from a warning at a glance."
avoid_when:
- "Orange, green and amber would all mean the same generic status."
- "The product already assigns conflicting colors to those states."
parameters:
- 'Fixed: Status is paired with a visible word and shape.'
- 'Variable: Use neutral chassis gray, one orange arm indicator, green verified and amber caution.'
- 'Fallback: Use text, icon shape and a solid separator under forced colors.'
responsive: "390px: put each lamp and label beside its control in one column. 1440px: align the same triad through the bordered control bays."
purposes: [OPERATE, LEARN]
ambition: [RESTRAINED]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SURFACE]
technical_complexity: simple
visual_complexity: minimal
source_url: https://teenage.engineering/products/op-1
relations:
  INSPIRED_BY:
  - FF-SRC-0023
---

# Industrial signal triad

## Mechanism

```css
.chassis { --ground: #E4E8E9; --ink: #172125; color: var(--ink); background: var(--ground); }
.signal {
  --lamp: #474E52;
  display: inline-flex; align-items: center; gap: .45em;
}
.signal::before { content: ""; inline-size: .65em; block-size: .65em; background: var(--lamp); border: 1px solid currentColor; }
.signal[data-state="armed"] { --lamp: #9A351F; }
.signal[data-state="verified"] { --lamp: #176448; }
.signal[data-state="caution"] { --lamp: #A06500; }
```

## Verify

Pair every signal color with a readable status word.

## Sources

[FF-SRC-0023](../../observatory/sources/brand-objects/te-product.md)
