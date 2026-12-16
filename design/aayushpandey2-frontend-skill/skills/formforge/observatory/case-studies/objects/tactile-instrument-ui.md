---
id: FF-STUDY-0034
schema_version: 1
kind: study
title: Tactile hardware instrument controls and readout
summary: Pair rotary input and a fixed annotated display with immediate feedback.
category: expressive
status: active
purposes:
- OPERATE
- LEARN
ambition:
- EXPRESSIVE
source_url: https://teenage.engineering/products/op-1
relations:
  INSPIRED_BY:
  - FF-SRC-0023
  - FF-SRC-0050
  COMPLEMENTS:
  - FF-TECH-0078
  - FF-REC-0010
---

# Tactile hardware instrument controls and readout

The OP–1 field guide indexes the hardware overview, encoder commands and working modes separately.

## Transfer

Use readable channel names and show the resolved route at the connection point.

```html
<form method="get" action="/route">
  <label>Input <select name="source"><option>Mic 1</option><option>Line 1</option></select></label>
  <label>Output <select name="destination"><option>Monitor L</option><option>Monitor R</option></select></label>
  <button>Preview route</button>
</form>
<p role="status"><strong>Current route:</strong> Mic 1 → Monitor L.</p>
<svg viewBox="0 0 100 24" aria-hidden="true" width="100">
  <path d="M8 6h30l24 12h30" stroke="#315F4A" stroke-width="2" fill="none"/>
</svg>
```

Hands-on hardware feel and live web behavior were outside scope.

[FF-SRC-0023](../../sources/brand-objects/te-product.md) · [FF-SRC-0050](../../sources/motion-space/apple-fluid-interfaces.md) · [FF-TECH-0078](../../../atlas/product/hardware-patchbay-configurator.md) · [FF-REC-0010](../../../laboratory/rotary-dial-picker/RECIPE.md)
