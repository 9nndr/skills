---
id: FF-REC-0012
schema_version: 1
kind: recipe
title: "Diagonal split hero"
summary: "Pair a diagonal media mask with oversized backdrop type and a clear reading order."
source_url: https://www.w3.org/TR/css-masking-1/
compatibility: "Native Grid and clip-path on the media only."
files:
- demo.html
- style.css
entrypoint: demo.html
license: MIT
relations:
  COMPLEMENTS:
  - FF-TECH-0049
  - FF-TECH-0087
---

# Diagonal split hero

Open [demo.html](demo.html) directly and adapt [style.css](style.css) to the project. Check the wide mask and narrow stack. Tab to the link and press Enter to reach the reading section.

## Key Syntax

```css
@media (min-width: 46.01rem) {
  .art { clip-path: polygon(22% 0, 100% 0, 100% 100%, 0 100%); }
}
```

## Verify

Compare the split at wide and narrow widths, then Tab to the link and use Enter to focus the reading section.

## Related knowledge

- [FF-TECH-0049](../../atlas/composition/cinematic-diagonal-split-hero.md)
- [FF-TECH-0087](../../atlas/typography/giant-watermark-backdrop-type.md)

[Original resource](https://www.w3.org/TR/css-masking-1/)
