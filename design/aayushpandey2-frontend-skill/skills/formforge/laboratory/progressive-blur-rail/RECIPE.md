---
id: FF-REC-0008
schema_version: 1
kind: recipe
title: "Progressive blur showcase rail"
summary: "Apply localized layered backdrop blur at both rail edges and behind readable artwork captions."
source_url: https://www.w3.org/TR/filter-effects-2/
compatibility: "Local CSS layers enhance an ordinary horizontal scroll area."
files:
- demo.html
- style.css
entrypoint: demo.html
license: MIT
relations:
  COMPLEMENTS:
  - FF-TECH-0101
---

# Progressive blur showcase rail

Open [demo.html](demo.html) directly and adapt [style.css](style.css) to the project. Arrow through the focusable rail. Disable backdrop filters to check that the captions stay readable.

## Key Syntax

```css
@supports (backdrop-filter: blur(1px)) and (mask-image: linear-gradient(#000000, transparent)) {
  .rail-edge { pointer-events: none; backdrop-filter: blur(10px); }
  .rail-edge.start { mask-image: linear-gradient(to right, #000000, transparent); }
  .rail-edge.end { mask-image: linear-gradient(to left, #000000, transparent); }
}
```

## Verify

Tab to the rail, use both horizontal arrows, and scroll to the final caption under both motion preferences.

## Related knowledge

- [FF-TECH-0101](../../atlas/visual-effects/progressive-edge-blur-mask.md)

[Original resource](https://www.w3.org/TR/filter-effects-2/)
