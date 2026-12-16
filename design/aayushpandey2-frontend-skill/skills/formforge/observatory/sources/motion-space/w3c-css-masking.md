---
id: FF-SRC-0083
schema_version: 1
kind: source
title: CSS Masking Level 1
summary: "Clip visual layers and reserve a stable box for captions and controls."
url: https://www.w3.org/TR/css-masking-1/
redistribution: REFERENCE_ONLY
---

# CSS Masking Level 1

```css
.media { overflow: clip; background: #34303A; }
.media img { display: block; width: 100%; height: auto; }
@media (min-width: 48rem) {
  .media img { clip-path: polygon(18% 0, 100% 0, 100% 100%, 0 100%); }
}
.media + figcaption { color: #26252D; }
```

[Original resource](https://www.w3.org/TR/css-masking-1/)
