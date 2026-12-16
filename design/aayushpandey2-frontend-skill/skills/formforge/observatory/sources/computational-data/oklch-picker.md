---
id: FF-SRC-0081
schema_version: 1
kind: source
title: OKLCH Color Picker
summary: The interactive picker shows lightness, chroma and hue with display-gamut context.
category: documentation
status: active
url: https://oklch.com/
creator: Evil Martians
redistribution: REFERENCE_ONLY
---

# OKLCH Color Picker

## Formforge example

```css
:root {
  --canvas: oklch(.97 .012 90);
  --ink: oklch(.26 .025 195);
  --accent: oklch(.49 .088 183);
}
body { color: var(--ink); background: var(--canvas); }
a { color: var(--accent); }
```

[Original resource](https://oklch.com/)
