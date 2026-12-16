---
id: FF-SRC-0094
schema_version: 1
kind: source
title: "Heroicons Animated"
summary: "Compare state-driven icon transitions across framework implementations."
category: motion-space
status: active
url: https://github.com/Aniket-508/heroicons-animated
redistribution: REFERENCE_ONLY
---

# Heroicons Animated

The MIT project supplies framework components. Drive the native disclosure chevron from the same expanded state as the panel.

## Formforge example

```css
.chevron { stroke: currentColor; transform-origin: center; transform-box: fill-box; }
[aria-expanded="true"] .chevron { transform: rotate(180deg); }
@media (prefers-reduced-motion: no-preference) {
  .chevron { transition: transform .18s ease-out; }
}
```

[Original resource](https://github.com/Aniket-508/heroicons-animated)
