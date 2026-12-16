---
id: FF-TECH-0085
schema_version: 1
kind: technique
title: "Guided interactive playground"
summary: "Preset pills and an immediate preview invite experimentation with a direct reset path."
category: product
entry_type: pattern
taste_theme: "T10 Kinetic Campaign"
status: active
compatibility: "Native HTML and CSS with optional local JavaScript."
select_when:
- "A new feature is easier to learn through a safe local experiment."
- "Two or three preset examples cover meaningful choices."
avoid_when:
- "The preview can trigger real transactions or erase production data."
- "A novelty animation delays access to the actual controls."
parameters:
- 'Fixed: The playground uses safe sample state and has a clearly named Reset.'
- 'Variable: Use bright preset pills, one short feedback animation and a stable result frame.'
- 'Fallback: Keep the instant preview and reset while disabling motion effects.'
responsive: "390px: put presets above the result and keep Reset within the same flow. 1440px: use a two-track controls-and-preview layout with a stable result area."
purposes: [LEARN, EXPLORE, EXPERIENCE]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SURFACE]
technical_complexity: moderate
visual_complexity: moderate
source_url: https://motion-primitives.com/docs/animated-group
relations:
  USES_ASSET:
  - FF-AST-0006
  INSPIRED_BY:
  - FF-SRC-0065
---

# Guided interactive playground

## Mechanism

```html
<form id="preset">
  <fieldset><legend>Preview lighting</legend>
    <label><input type="radio" name="lighting" value="Soft" checked> Soft</label>
    <label><input type="radio" name="lighting" value="Hard"> Hard</label>
  </fieldset>
  <output role="status">Soft</output><button type="reset">Reset</button>
</form>
<script>
const form = document.querySelector('#preset'), output = form.querySelector('output');
form.onchange = () => { output.value = form.elements.lighting.value; };
form.onreset = () => { output.value = 'Soft'; };
</script>
<style>#preset { background: #FFFDF5; color: #1A1A2E; }</style>
```

## Verify

Use actual preset controls and keep a direct reset path.

## Sources

[FF-SRC-0065](../../observatory/sources/brand-objects/motion-primitives.md) · [FF-AST-0006](../../assets/gooey-metaball-loader/ASSET.md)
