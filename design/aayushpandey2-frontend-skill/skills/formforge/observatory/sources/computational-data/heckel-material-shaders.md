---
id: FF-SRC-0063
schema_version: 1
kind: source
title: Maxime Heckel on painterly and refraction shaders
summary: The two articles explore painterly filtering and the components of simulated refraction and dispersion.
category: documentation
status: active
url: https://blog.maximeheckel.com/posts/on-crafting-painterly-shaders/
creator: Maxime Heckel
purposes:
- LEARN
- EXPERIENCE
ambition:
- RESTRAINED
- EXPRESSIVE
topics:
- painterly filtering
- refraction
- dispersion
accessed_on: '2026-12-11'
redistribution: REFERENCE_ONLY
---

# Maxime Heckel on painterly and refraction shaders

## Formforge example

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 140 66">
  <defs><filter id="paper"><feTurbulence baseFrequency=".045 .22" numOctaves="2" seed="21"/></filter></defs>
  <path d="M0 0h140v66H0z" fill="#2A3630"/>
  <rect width="140" height="66" filter="url(#paper)" opacity=".24"/>
  <path d="M15 48 56 16l36 18 39-14" fill="none" stroke="#D0DFBF" stroke-width="2"/>
</svg>
```

[Original resource](https://blog.maximeheckel.com/posts/on-crafting-painterly-shaders/)
