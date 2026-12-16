---
id: FF-SRC-0054
schema_version: 1
kind: source
title: Ahmad Shadeed on Modern CSS Section Layout and Defensive CSS
summary: The section layout responds to available container width. Defensive CSS shows how an intrinsic track minimum can cause overflow.
category: documentation
status: active
url: https://defensivecss.dev/tip/grid-min-content-size/
creator: Ahmad Shadeed
purposes:
- INFORM
- LEARN
ambition:
- RESTRAINED
- EXPRESSIVE
topics:
- intrinsic sizing
- grid
accessed_on: '2026-12-11'
redistribution: REFERENCE_ONLY
---

# Ahmad Shadeed on Modern CSS Section Layout and Defensive CSS

## Formforge example

```css
.columns {
  display: grid;
  grid-template-columns: minmax(0,1fr) auto;
}
.columns > * { min-inline-size: 0; overflow-wrap: anywhere; }
.columns img { display: block; max-inline-size: 100%; height: auto; }
```

[Original resource](https://defensivecss.dev/tip/grid-min-content-size/)
