---
id: FF-SRC-0062
schema_version: 1
kind: source
title: The Book of Shaders on shaping functions
summary: The chapter uses step and smoothstep to change the edge of a threshold.
category: documentation
status: active
url: https://thebookofshaders.com/05/
creator: Patricio Gonzalez Vivo and Jen Lowe
purposes:
- LEARN
- EXPERIENCE
ambition:
- RESTRAINED
- EXPRESSIVE
topics:
- smoothstep
- gradient masks
accessed_on: '2026-12-11'
redistribution: REFERENCE_ONLY
---

# The Book of Shaders on shaping functions

## Formforge example

```css
.signal {
  --level: 62%;
  background: linear-gradient(90deg in oklch, #526673, #75E1B4);
  clip-path: inset(0 calc(100% - var(--level)) 0 0);
  block-size: .6rem;
}
```

[Original resource](https://thebookofshaders.com/05/)
