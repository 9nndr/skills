---
id: FF-TECH-0043
schema_version: 1
kind: technique
title: "Stamped border action bar"
summary: "A row of ink-edged action stamps snaps flat when a control is pressed."
category: components
entry_type: component
taste_theme: "T04 Neo-Brutalist"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A high-contrast campaign or civic action needs direct verbs."
- "A few buttons share one logical toolbar."
avoid_when:
- "Action labels are routinely long or localized into narrow slots."
- "Button depth could be mistaken for disabled status."
parameters:
- 'Fixed: Controls remain native and their hit boxes stay still.'
- 'Variable: Use 2px borders, a 4px hard shadow and a 2px press offset.'
- 'Fallback: Keep static borders and instant fill feedback under reduced motion.'
responsive: "390px: wrap buttons in DOM order and let the leading one fill a row. 1440px: align the stamps to an exposed horizontal rule."
purposes: [OPERATE, PERSUADE]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT]
technical_complexity: simple
visual_complexity: moderate
source_url: https://uiverse.io/
relations:
  INSPIRED_BY:
  - FF-SRC-0074
  - FF-SRC-0064
---

# Stamped border action bar

## Mechanism

```html
<div class="stamps">
  <button type="button">Mark ready</button>
  <button type="button">Return to draft</button>
</div>
<style>
.stamps { display: flex; flex-wrap: wrap; gap: .8rem; padding: .3rem; }
.stamps button { min-block-size: 44px; background: #E4FA36; color: #171717;
  border: 2px solid currentColor; box-shadow: 3px 3px currentColor; }
.stamps button:active { box-shadow: 1px 1px currentColor; }
</style>
```

## Verify

Give the toolbar room for its offset shadows and focus rings.

## Sources

[FF-SRC-0074](../../observatory/sources/brand-objects/uiverse.md) · [FF-SRC-0064](../../observatory/sources/brand-objects/21st-dev.md)
