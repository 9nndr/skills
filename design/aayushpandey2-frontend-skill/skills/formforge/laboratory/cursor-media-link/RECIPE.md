---
id: FF-REC-0011
schema_version: 1
kind: recipe
title: "Cursor media links"
summary: "Preview two linked field plates on hover or focus within viewport bounds."
source_url: https://html.spec.whatwg.org/multipage/links.html#links
compatibility: "Inline JavaScript positions an illustrated preview; ordinary links point to in-flow figures."
files:
- demo.html
- style.css
entrypoint: demo.html
license: MIT
relations:
  COMPLEMENTS:
  - FF-TECH-0076
---

# Cursor media links

Open [demo.html](demo.html) directly and adapt [style.css](style.css) to the project. Tab to each link, dismiss the preview with Escape and follow the link with Enter. Hover into the preview and test a short viewport.

## Key Syntax

```css
.preview { visibility: hidden; }
.preview-ready a:focus-within:not(.dismissed) .preview { visibility: visible; }
@media (hover: hover) and (pointer: fine) {
  .preview-ready a:hover:not(.dismissed) .preview { visibility: visible; }
}
```

## Verify

Tab through links, dismiss with Escape, move the pointer into the preview, and follow links near viewport edges.

## Related knowledge

- [FF-TECH-0076](../../atlas/objects/floating-glass-preview-card.md)

[Original resource](https://html.spec.whatwg.org/multipage/links.html#links)
