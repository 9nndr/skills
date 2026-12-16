---
id: FF-TECH-0045
schema_version: 1
kind: technique
title: "Pill tag habitat filter"
summary: "An earthy multi-select pill row filters habitats with clear pressed states and an empty result path."
category: components
entry_type: component
taste_theme: "T07 Botanical"
status: active
compatibility: "Use native form controls and CSS."
select_when:
- "Several habitat traits can be selected together."
- "The result count changes immediately and categories have short names."
avoid_when:
- "Users need one exclusive choice."
- "Each tag opens a destination instead of changing the current view."
parameters:
- 'Fixed: Each choice keeps a label and selected state with a visible count.'
- 'Variable: Use sage and clay backing tokens, compact rounded pills and an optional check mark.'
- 'Fallback: Use native checkbox labels and plain visible checks in forced colors.'
responsive: "390px: wrap the chips into rows above the result list and keep Clear visible. 1440px: align the chips beside a persistent result count with space to wrap."
purposes: [EXPLORE, OPERATE]
ambition: [RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT]
technical_complexity: simple
visual_complexity: moderate
source_url: https://ui.shadcn.com/
relations:
  INSPIRED_BY:
  - FF-SRC-0071
---

# Pill tag habitat filter

## Mechanism

```html
<form action="/habitats" method="get" class="habitat">
  <fieldset>
    <legend>Habitats</legend>
    <label><input type="checkbox" name="habitat" value="marsh"> Marsh</label>
    <label><input type="checkbox" name="habitat" value="wood"> Woodland</label>
  </fieldset>
  <button>Filter habitats</button>
</form>
<style>
.habitat label { display: inline-flex; padding: .55rem; border: 1px solid #405745; border-radius: 99rem; }
.habitat label:has(:checked) { color: #163627; background: #DDE9CF; }
</style>
```

## Verify

Retain native checkbox state and define an empty result message in the actual query.

## Sources

[FF-SRC-0071](../../observatory/sources/operations/shadcn-ui.md)
