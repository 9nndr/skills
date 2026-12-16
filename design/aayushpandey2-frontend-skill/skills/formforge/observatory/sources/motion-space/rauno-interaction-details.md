---
id: FF-SRC-0048
schema_version: 1
kind: source
title: Invisible Details of Interaction Design
summary: Freiberg relates familiar gestures to interruption and precision around a zoom anchor.
category: documentation
status: active
url: https://rauno.me/craft/interaction-design
creator: Rauno Freiberg
purposes:
- EXPERIENCE
- EXPLORE
ambition:
- EXPRESSIVE
- EXPERIMENTAL
topics:
- gesture interruption
- zoom anchor
accessed_on: '2026-12-11'
redistribution: REFERENCE_ONLY
---

# Invisible Details of Interaction Design

## Formforge example

```css
.obsidian {
  --ground: #14191E; --rim: #53636F; --spot: #AFE9FF;
  color: #F0F6FA;
  border: 1px solid transparent; border-radius: .6rem; padding: 1rem;
  background: linear-gradient(var(--ground), var(--ground)) padding-box,
    radial-gradient(circle at var(--x, 55%) var(--y, 0%), var(--spot), var(--rim) 50%) border-box;
}
@media (forced-colors: active) { .obsidian { border-color: CanvasText; } }
```

[Original resource](https://rauno.me/craft/interaction-design) · [FF-TECH-0057](../../../atlas/materials/spotlight-hairline-obsidian.md)
