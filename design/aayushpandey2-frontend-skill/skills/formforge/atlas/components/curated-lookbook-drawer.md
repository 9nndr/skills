---
id: FF-TECH-0044
schema_version: 1
kind: technique
title: "Curated lookbook drawer"
summary: "A slow-opening editorial sheet reveals specifications beside a generous image and serif index."
category: components
entry_type: component
taste_theme: "T06 Editorial Luxury"
status: active
compatibility: "Native HTML and CSS with optional local JavaScript."
select_when:
- "A collection item needs detailed specifications without leaving its index."
- "The reader can orient from one representative portrait."
avoid_when:
- "Users compare many items simultaneously."
- "A drawer would hide critical price or eligibility details."
parameters:
- 'Fixed: The index item, detail heading and close control retain stable names.'
- 'Variable: Use a 26–34rem sheet, 24–48px gutters and a 280–380ms entry.'
- 'Fallback: Open the complete sheet instantly under reduced motion or link to details without script.'
responsive: "390px: use a full-width sheet with a scrolling body and clear top close button. 1440px: pin the sheet to one side and keep a visible margin beside the artwork."
purposes: [PERSUADE, EXPLORE, INFORM]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT]
technical_complexity: moderate
visual_complexity: moderate
source_url: https://base-ui.com/
relations:
  INSPIRED_BY:
  - FF-SRC-0070
---

# Curated lookbook drawer

## Mechanism

```html
<button id="show-specs" type="button">Specifications</button>
<dialog id="specs" aria-labelledby="spec-title">
  <h2 id="spec-title">01 · Field jacket</h2>
  <dl><dt>Material</dt><dd>Waxed cotton</dd><dt>Weight</dt><dd>620 g</dd></dl>
  <form method="dialog"><button>Close specifications</button></form>
</dialog>
<style>
#specs { background: #0E0D0C; color: #F2ECE1; margin: 0 0 0 auto; max-block-size: 100dvh; min-block-size: 100%; overflow: auto; }
#specs::backdrop { background: #100E1370; }
</style>
<script>
document.querySelector('#show-specs').onclick = () => document.querySelector('#specs').showModal();
</script>
```

## Verify

Keep the long specification inside a named scrollable sheet.

## Sources

[FF-SRC-0070](../../observatory/sources/operations/base-ui.md)
