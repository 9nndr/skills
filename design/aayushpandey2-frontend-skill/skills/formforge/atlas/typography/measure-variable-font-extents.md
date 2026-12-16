---
id: FF-TECH-0011
schema_version: 1
kind: technique
title: Measure variable font extents
summary: Measure the shaped label across an intended axis range before using the change in a width-constrained slot.
category: typography
entry_type: technique
taste_theme: "T01 Swiss"
status: active
compatibility: Requires an approved variable face with documented axes, plus a usable fallback for the same content.
select_when:
- A repeated label, campaign title or control needs a meaningful change of emphasis within one family.
- A fontmaker documents stable advances across the intended axis range and the layout has a defined width budget.
avoid_when:
- The role changes from proportional to mono inside a slot sized for proportional text.
- Loading, script coverage or permissions for the exact face are unresolved and the brief cannot use the fallback.
parameters:
- 'Fixed: Keep font version, string, size, language, script direction, spacing and shaping features fixed during comparison.'
- 'Variable: Measure the chosen axis and actual combinations within the intended text measures.'
- 'Fallback: Size for the widest shaped result, fallback, line wrap and enlargement.'
responsive: "390px: allow full labels to wrap. 1440px: check the same longest strings in their actual narrow slot."
purposes: [INFORM, OPERATE, EXPERIENCE]
ambition: [PRESERVE, RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [ELEMENT, COMPONENT, SURFACE]
technical_complexity: moderate
visual_complexity: moderate
source_url: https://www.recursive.design/
relations:
  INSPIRED_BY:
  - FF-STUDY-0032
  - FF-SRC-0041
  COMPLEMENTS:
  - FF-TECH-0012
---

# Measure variable font extents

## Mechanism

```html
<div class="specimens"><span>Queue 04</span><span>Queue 04</span></div>
<style>
.specimens { display: grid; grid-template-columns: max-content; gap: .4rem; color: #242B29; }
.specimens span { font: 2rem Recursive, ui-monospace, monospace; }
.specimens span:first-child { font-variation-settings: "wght" 350, "MONO" 0; }
.specimens span:last-child { font-variation-settings: "wght" 800, "MONO" 1; }
</style>
<script>
console.table([...document.querySelectorAll('.specimens span')].map(node => ({ inkSlot: node.scrollWidth })));
</script>
```

## Verify

Size the slot from measured specimen widths in each required script.

## Sources

[FF-SRC-0041](../../observatory/sources/editorial-type/recursive.md) · [Recursive case study](../../observatory/case-studies/type/typographic-axes-and-extent.md) · [Script and role planning](roles-and-script-fallbacks.md)
