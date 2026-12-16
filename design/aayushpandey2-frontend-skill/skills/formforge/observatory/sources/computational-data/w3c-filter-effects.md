---
id: FF-SRC-0084
schema_version: 1
kind: source
title: Filter Effects Level 2
summary: "Separate the filter plane from opaque text and keep a solid fallback."
url: https://www.w3.org/TR/filter-effects-2/
redistribution: REFERENCE_ONLY
---

# Filter Effects Level 2

```css
.frost { color: #17283A; background: #ECF4FA; border: 1px solid #678095; }
@supports (backdrop-filter: blur(8px)) {
  .frost { background: #ECF4FADE; backdrop-filter: blur(8px); }
}
.frost p { background: #ECF4FA; padding: .5rem; }
```

[Original resource](https://www.w3.org/TR/filter-effects-2/)
