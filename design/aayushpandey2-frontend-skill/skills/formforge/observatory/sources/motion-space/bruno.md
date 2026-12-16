---
id: FF-SRC-0027
schema_version: 1
kind: source
title: Bruno Simon’s driveable portfolio
summary: The author’s public page invites visitors to drive through a world to discover work and hidden content.
category: website
status: active
url: https://bruno-simon.com/
creator: Bruno Simon with collaborators including Kounine
purposes:
- EXPERIENCE
- EXPLORE
ambition:
- EXPRESSIVE
- EXPERIMENTAL
topics:
- spatial-navigation
- input
- three-dimensional
accessed_on: '2026-12-03'
license: Older repository terms cannot be carried forward to the current site or its soundtrack and models. No assets or code reused.
redistribution: REFERENCE_ONLY
---

# Bruno Simon’s driveable portfolio

## Formforge example

```html
<nav aria-label="Node list"><ul><li><a href="#intake">Intake</a></li><li><a href="#out">Output</a></li></ul></nav>
<div class="camera" tabindex="0" role="region" aria-label="Node canvas">
  <div class="nodes"><article id="intake" tabindex="-1">Intake</article><article id="out" tabindex="-1">Output</article></div>
</div>
<style>
.camera { overflow: auto; max-block-size: 45dvh; border: 1px solid #647681; }
.nodes { display: flex; min-inline-size: 40rem; gap: 9rem; padding: 3rem; }
.nodes article:target { outline: 3px solid #196BB2; }
</style>
```

[Original resource](https://bruno-simon.com/) · [FF-TECH-0084](../../../atlas/product/spatial-canvas-node-studio.md)
