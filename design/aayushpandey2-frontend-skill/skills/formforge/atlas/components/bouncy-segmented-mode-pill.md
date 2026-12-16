---
id: FF-TECH-0048
schema_version: 1
kind: technique
title: "Bouncy segmented mode pill"
summary: "A spring indicator moves between bright mode options while their labels and hit areas stay still."
category: components
entry_type: component
taste_theme: "T10 Kinetic Campaign"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "Two to four exclusive modes affect the same local preview."
- "The active icon can change without redefining the label."
avoid_when:
- "Choice commits a destructive action immediately."
- "Options require variable-width animated hit areas."
parameters:
- 'Fixed: The selected radio and visible indicator move together.'
- 'Variable: Use equal segments, an overshoot below 8% and 160–240ms settling.'
- 'Fallback: Snap the indicator instantly and show the selected border in forced colors.'
responsive: "390px: use a full-width pill and stack the controls if labels wrap twice. 1440px: use equal bounded segments and keep the preview separate."
purposes: [OPERATE, EXPLORE, EXPERIENCE]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT]
technical_complexity: moderate
visual_complexity: moderate
source_url: https://magicui.design/
relations:
  USES_ASSET:
  - FF-AST-0015
  IMPLEMENTED_BY:
  - FF-REC-0006
  INSPIRED_BY:
  - FF-SRC-0072
---

# Bouncy segmented mode pill

## Mechanism

```html
<fieldset class="modes">
  <legend>Stage view</legend>
  <label><input type="radio" name="view" checked> List</label>
  <label><input type="radio" name="view"> Grid</label>
</fieldset>
<style>
.modes label { display: inline-flex; align-items: center; padding: .5rem; border-radius: 99rem; }
.modes label:has(:checked) { background: #FCEEFF; color: #4F1651; }
@media (prefers-reduced-motion: no-preference) {
  .modes input { transition: scale .3s linear(0,.6 25%,1.08 54%,1); }
  .modes input:checked { scale: 1.18; }
}
</style>
```

## Verify

Use radio behavior for the selection and animate only the indicator.

## Sources

[FF-SRC-0072](../../observatory/sources/brand-objects/magic-ui.md) · [FF-REC-0006](../../laboratory/mode-instruments/RECIPE.md) · [FF-AST-0015](../../assets/magnetic-spark-burst/ASSET.md)
