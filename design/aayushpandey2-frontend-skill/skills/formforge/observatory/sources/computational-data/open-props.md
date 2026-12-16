---
id: FF-SRC-0077
schema_version: 1
kind: source
title: Open Props
summary: Named CSS custom properties provide primitives for palettes, spacing and motion.
category: documentation
status: active
url: https://open-props.style/
creator: Open Props
redistribution: REFERENCE_ONLY
---

# Open Props

## Formforge example

```css
:root {
  --paper: #F5F1E8;
  --ink: #252B2C;
  --step-1: .5rem; --step-2: 1rem;
}
.note { color: var(--ink); background: var(--paper); padding: var(--step-2); }
```

[Original resource](https://open-props.style/)
