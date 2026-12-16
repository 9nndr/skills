---
id: FF-REC-0001
schema_version: 1
kind: recipe
title: "Responsive editorial grid"
summary: "Offset a figure on a 12-track composition that reads in order on mobile."
source_url: https://www.w3.org/TR/css-grid-2/
compatibility: "Native grid with a CSS print proof and a document-flow baseline."
files:
- demo.html
- style.css
- ../print-proof.css
entrypoint: demo.html
license: MIT
relations:
  COMPLEMENTS:
  - FF-TECH-0001
---

# Responsive editorial grid

Open [demo.html](demo.html) directly. Keep the header, figure and section in reading
order. Copy [style.css](style.css) and [print-proof.css](../print-proof.css). Vary the 52rem breakpoint, track spans, text measure and
gutter together. The visible seam is the figure’s top rule. Scope the demo’s root styles
when integrating it. No motion or JavaScript is required.

## Key Syntax

```css
@media (min-width: 52rem) {
  .feature { display: grid; grid-template-columns: repeat(12, minmax(0, 1fr)); column-gap: 1rem; }
  .feature > header { grid-column: 1 / 8; }
  .feature > figure { grid-column: 6 / -1; }
  .feature > section { grid-column: 1 / 6; }
}
```

## Verify

Check 320px and 1100px widths, long titles, source order and figure description.

## Related knowledge

- COMPLEMENTS [FF-TECH-0001](../../atlas/composition/visible-structural-grid.md).

[Original resource](https://www.w3.org/TR/css-grid-2/)
