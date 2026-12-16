---
id: FF-STUDY-0023
schema_version: 1
kind: study
title: Bruno Simon and spatial browsing with explicit recovery
summary: Treat the exploratory world as a discovery layer, with destinations, camera control, recovery and input alternatives designed as a contract.
category: expressive
status: active
purposes:
- EXPERIENCE
- EXPLORE
ambition:
- EXPRESSIVE
source_url: https://bruno-simon.com/
relations:
  INSPIRED_BY:
  - FF-SRC-0027
  COMPLEMENTS:
  - FF-TECH-0084
---

# Bruno Simon and spatial browsing with explicit recovery

Bounded hardware-enabled samples revealed a luminous ring and then a car and vegetation against a marked dark field.

## Transfer

Expose nodes through the same anchor targets in the canvas and accessible list.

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

Partial live desktop scene and author control inventory. Driving, project arrival and touch remain unverified.

[FF-SRC-0027](../../sources/motion-space/bruno.md) · [FF-TECH-0084](../../../atlas/product/spatial-canvas-node-studio.md)
