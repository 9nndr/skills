---
id: FF-SRC-0072
schema_version: 1
kind: source
title: Magic UI
summary: A component catalog shows focused visual and motion accents.
category: documentation
status: active
url: https://magicui.design/
creator: Magic UI
redistribution: REFERENCE_ONLY
---

# Magic UI

## Formforge example

```css
.shine { color: #342340; background: #F3CDEB; border: 1px solid #74446E; }
@media (hover: hover) and (prefers-reduced-motion: no-preference) {
  .shine { transition: transform 360ms linear(0,.6 25%,1.08 50%,1); }
  .shine:hover { transform: translateY(-2px); }
}
```

[Original resource](https://magicui.design/)
