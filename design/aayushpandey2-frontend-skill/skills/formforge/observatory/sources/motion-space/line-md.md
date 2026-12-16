---
id: FF-SRC-0090
schema_version: 1
kind: source
title: "Material Line Icons"
summary: "Use a normalized stroke to draw a complete line icon in one pass."
category: motion-space
status: active
url: https://github.com/cyberalien/line-md
redistribution: REFERENCE_ONLY
---

# Material Line Icons

MIT. The [library survey](https://uithings.com/animated-open-source-icon-libraries) counted 1,218 icons. The repository also offers frame sequences.

## Formforge example

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" aria-hidden="true">
  <style>
    @media (prefers-reduced-motion: no-preference) {
      .ff-done { animation: ff-draw .35s ease-out; }
      @keyframes ff-draw { from { stroke-dashoffset: 1; } }
    }
  </style>
  <path class="ff-done" pathLength="1" stroke-dasharray="1" d="M4 12l5 5L20 6"
        fill="none" stroke="currentColor" stroke-width="2"/>
</svg>
```

[Original resource](https://github.com/cyberalien/line-md)
