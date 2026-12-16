---
id: FF-SRC-0082
schema_version: 1
kind: source
title: CSS Grid Layout Level 2
summary: "Shared tracks and intrinsic sizing for cards, panels and editorial grids."
url: https://www.w3.org/TR/css-grid-2/
redistribution: REFERENCE_ONLY
---

# CSS Grid Layout Level 2

```css
.tiles { display: grid; grid-template-columns: minmax(0, 3fr) minmax(0, 2fr); gap: .75rem; }
.tiles article { grid-column: 1 / -1; display: grid; grid-template-columns: minmax(0, 1fr) auto; }
@supports (grid-template-columns: subgrid) {
  .tiles article { grid-template-columns: subgrid; }
}
.tiles article > * { min-inline-size: 0; }
```

[Original resource](https://www.w3.org/TR/css-grid-2/)
