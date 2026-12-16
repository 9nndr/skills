---
id: FF-SRC-0088
schema_version: 1
kind: source
title: "Ultra Lab motion icons"
summary: "Inline micro-icons inherit currentColor and respect reduced motion."
category: motion-space
status: active
url: https://github.com/ppcvote/ultralab-anim-icons
redistribution: REFERENCE_ONLY
---

# Ultra Lab motion icons

The MIT collection uses SVG and CSS. Let keyboard focus trigger the same feedback as hover.

## Formforge example

```css
button .arrow { stroke: currentColor; fill: none; }
button:focus-visible { outline: 2px solid #1551BD; }
@media (prefers-reduced-motion: no-preference) {
  button .arrow { transition: transform 160ms ease-out; }
  button:is(:hover,:focus-visible) .arrow { transform: translateX(2px); }
}
```

[Original resource](https://github.com/ppcvote/ultralab-anim-icons)
