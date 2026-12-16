---
id: FF-TECH-0078
schema_version: 1
kind: technique
title: "Hardware patchbay configurator"
summary: "A machined workbench pairs tactile labeled controls and route leaders with an exact live readout."
category: product
entry_type: pattern
taste_theme: "T02 Industrial"
status: active
compatibility: "Native HTML and CSS with optional local JavaScript."
select_when:
- "Users adjust a few related parameters before applying them."
- "A connection diagram clarifies the result of a setting."
avoid_when:
- "Controls would mimic knobs without exposing units and bounds."
- "Live output changes would commit dangerous settings immediately."
parameters:
- 'Fixed: Draft and applied state stay distinct and displayed units match the model.'
- 'Variable: Use neutral hardware bays, 1px leaders and fixed-width value readouts.'
- 'Fallback: Use a labeled native form, text connection summary and instant feedback under reduced motion.'
responsive: "390px: group controls above the current-value readout and put route details below. 1440px: place bays next to a fixed diagnostic readout and match labels to wireframe leaders."
purposes: [OPERATE, LEARN, EXPLORE]
ambition: [RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SURFACE]
technical_complexity: moderate
visual_complexity: moderate
source_url: https://teenage.engineering/products/op-1
relations:
  INSPIRED_BY:
  - FF-SRC-0023
---

# Hardware patchbay configurator

## Mechanism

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

## Verify

Use readable channel names and show the resolved route at the connection point.

## Sources

[FF-SRC-0023](../../observatory/sources/brand-objects/te-product.md) · [FF-STUDY-0034](../../observatory/case-studies/objects/tactile-instrument-ui.md)
