---
id: FF-SRC-0087
schema_version: 1
kind: source
title: CSS Compositing and Blending
summary: "Isolate blend groups so image treatment leaves surrounding text and controls untouched."
url: https://www.w3.org/TR/compositing-1/
redistribution: REFERENCE_ONLY
---

# CSS Compositing and Blending

```css
.ink-image { isolation: isolate; background: #E3B052; }
.ink-image img {
  display: block; width: 100%;
  mix-blend-mode: multiply;
  filter: grayscale(1);
}
.ink-image + figcaption { color: #302721; background: #F7F0DC; }
```

[Original resource](https://www.w3.org/TR/compositing-1/)
