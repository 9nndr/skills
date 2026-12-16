---
id: FF-TECH-0041
schema_version: 1
kind: technique
title: "Rotary dial number picker"
summary: "A tactile scroll-snap wheel focuses a numeric choice on a fixed center detent."
category: components
entry_type: component
taste_theme: "T02 Industrial"
status: active
compatibility: "Native HTML and CSS with optional local JavaScript."
select_when:
- "The user chooses a short ordered set of rates or gains."
- "Adjacent values help predict the effect of selection."
avoid_when:
- "Free entry or a continuous value is required."
- "Keyboard selection cannot be synchronized with the wheel."
parameters:
- 'Fixed: One named detent matches the exported value.'
- 'Variable: Use 44–64px option slots, a 1px index line and at most 12% extra central scale.'
- 'Fallback: Use a native select without script and remove transitions under reduced motion.'
responsive: "390px: show the center and two neighboring values where they fit. 1440px: expose up to seven adjacent ticks around the centered detent."
purposes: [OPERATE, EXPLORE]
ambition: [RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT]
technical_complexity: moderate
visual_complexity: moderate
source_url: https://www.w3.org/WAI/ARIA/apg/patterns/listbox/
relations:
  INSPIRED_BY:
  - FF-SRC-0057
---

# Rotary dial number picker

## Mechanism

```html
<label>Frame rate
  <select name="fps"><option>12</option><option selected>24</option><option>48</option></select>
</label>
<style>
.wheel { display: flex; overflow-x: auto; scroll-snap-type: x mandatory; }
.wheel::before, .wheel::after { content: ""; flex: 0 0 calc(50% - 2rem); }
.wheel [role="option"] { flex: 0 0 4rem; scroll-snap-align: center; }
.wheel [aria-selected="true"] { font-weight: 800; }
</style>
<style>select[name="fps"] { background: #E6E7E2; color: #18181B; }</style>
```

## Verify

Keep a native choice available until an enhanced scroll-snap control finishes setup.

## Sources

[FF-SRC-0057](../../observatory/sources/operations/apg-listbox.md) · [FF-REC-0010](../../laboratory/rotary-dial-picker/RECIPE.md)
