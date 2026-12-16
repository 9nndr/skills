---
id: FF-SRC-0093
schema_version: 1
kind: source
title: "Lucide Animated"
summary: "Study spring timing and tap feedback across more than 350 Lucide animations."
category: motion-space
status: active
url: https://uithings.com/animated-open-source-icon-libraries
redistribution: REFERENCE_ONLY
---

# Lucide Animated

The survey links the [MIT animation project](https://github.com/pqoqubbw/icons). Keep upstream icon notices. Translate timing into native CSS without importing Motion.

## Formforge example

```css
.save-icon { color: #5C7C62; transform-origin: center; transform-box: fill-box; }
@media (prefers-reduced-motion: no-preference) {
  .save-icon { transition: transform .32s ease-out;
    transition-timing-function: linear(0, .68 30%, 1.08 56%, .98 82%, 1); }
  button:is(:hover,:focus-visible) .save-icon { transform: scale(1.08); }
  button:active .save-icon { transform: scale(.88); }
}
```

[Original resource](https://uithings.com/animated-open-source-icon-libraries)
