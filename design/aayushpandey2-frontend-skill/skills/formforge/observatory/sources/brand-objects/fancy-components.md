---
id: FF-SRC-0068
schema_version: 1
kind: source
title: Fancy Components creative registry
summary: The Pixel Trail page exposes pixel scale and fade behavior as independent parameters.
category: documentation
status: active
url: https://www.fancycomponents.dev/docs/components/background/pixel-trail
creator: Daniel Petho
purposes:
- PERSUADE
- EXPERIENCE
ambition:
- EXPRESSIVE
- EXPERIMENTAL
topics:
- pixel trail
- pointer effect
accessed_on: '2026-12-11'
redistribution: REFERENCE_ONLY
---

# Fancy Components creative registry

## Formforge example

```css
.pixel-trail {
  --x: 50%; --y: 50%;
  background: #1E243A;
}
@media (hover: hover) and (prefers-reduced-motion: no-preference) {
  .pixel-trail:hover { background-image: radial-gradient(circle at var(--x) var(--y), #9CF5DC 0 3px, transparent 4px); }
}
```

[Original resource](https://www.fancycomponents.dev/docs/components/background/pixel-trail)
