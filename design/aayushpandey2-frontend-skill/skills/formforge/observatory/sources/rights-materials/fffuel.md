---
id: FF-SRC-0076
schema_version: 1
kind: source
title: "fffuel SVG tools"
summary: "Generate procedural grain, blobs, doodles and gradients with adjustable geometry."
category: rights-materials
status: active
url: https://www.fffuel.co/
redistribution: REFERENCE_ONLY
---

# fffuel SVG tools

Compare the noise frequency at final size. Use a small stitched texture and keep text in HTML.

## Formforge example

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" aria-hidden="true">
  <filter id="ff-grain" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency=".8" stitchTiles="stitch"/>
    <feColorMatrix type="saturate" values="0"/>
  </filter>
  <rect width="64" height="64" fill="#343436"/>
  <rect width="64" height="64" filter="url(#ff-grain)" opacity=".2"/>
</svg>
```

[Original resource](https://www.fffuel.co/)
