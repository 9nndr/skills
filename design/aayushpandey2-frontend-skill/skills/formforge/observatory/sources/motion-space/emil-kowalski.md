---
id: FF-SRC-0086
schema_version: 1
kind: source
title: Emil Kowalski interaction design
summary: "Match animation timing to intent and keep the endpoint available under reduced motion."
url: https://emilkowal.ski/
redistribution: REFERENCE_ONLY
---

# Emil Kowalski interaction design

```css
.confirm { border: 1px solid #345847; color: #1C3E33; }
@media (prefers-reduced-motion: no-preference) {
  .confirm[data-updated] { animation: nudge 180ms ease-out both; }
  @keyframes nudge { from { transform: translateY(3px); } to { transform: none; } }
}
```

[Original resource](https://emilkowal.ski/)
