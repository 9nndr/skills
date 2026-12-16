---
id: FF-SRC-0034
schema_version: 1
kind: source
title: React Bits stack and curved gallery examples
summary: The component page describes a timed or fling-driven stack.
category: documentation
status: active
url: https://reactbits.dev/components/stack
creator: React Bits
purposes:
- EXPERIENCE
- EXPLORE
ambition:
- EXPRESSIVE
- EXPERIMENTAL
topics:
- gallery
- layering
- input-alternatives
accessed_on: '2026-12-03'
license: Repository license inspected. It includes a Commons Clause restriction and explicit component redistribution limits. No copied recipe or dependency.
redistribution: REFERENCE_ONLY
---

# React Bits stack and curved gallery examples

## Formforge example

```css
.shelf-stack { display: grid; isolation: isolate; }
.shelf-stack figure { grid-area: 1 / 1; rotate: var(--rest, 0deg); }
.shelf-stack figure:nth-child(1) { --rest: -6deg; }
.shelf-stack figure:nth-child(3) { --rest: 6deg; }
.shelf-stack [data-current] { z-index: 1; rotate: 0deg; }
@media (prefers-reduced-motion: no-preference) {
  .shelf-stack figure { transition: rotate 180ms ease-out; }
}
```

[Original resource](https://reactbits.dev/components/stack) · [FF-TECH-0069](../../../atlas/motion/fanned-card-stack-spring.md)
