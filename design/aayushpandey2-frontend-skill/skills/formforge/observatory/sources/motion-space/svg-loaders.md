---
id: FF-SRC-0091
schema_version: 1
kind: source
title: "SVG Loaders"
summary: "Twelve standalone loaders use SVG timing without a JavaScript runtime."
category: motion-space
status: active
url: https://github.com/SamHerbert/SVG-Loaders
redistribution: REFERENCE_ONLY
---

# SVG Loaders

MIT. A CSS reset cannot stop SMIL. Swap in a static dot under reduced motion and provide a nearby status message.

## Formforge example

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" aria-hidden="true">
  <style>
    .ff-beat { display: none; }
    @media (prefers-reduced-motion: no-preference) { .ff-beat { display: inline; } }
  </style>
  <circle cx="12" cy="12" r="4" fill="#1657B8"/>
  <circle class="ff-beat" cx="12" cy="12" r="8" stroke="#1657B8" fill="none">
    <animate attributeName="opacity" values="1;0;1" dur="2s" repeatCount="indefinite"/>
  </circle>
</svg>
```

[Original resource](https://github.com/SamHerbert/SVG-Loaders)
