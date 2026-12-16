---
id: FF-STUDY-0032
schema_version: 1
kind: study
title: Recursive and stable label extents within selected axes
summary: Use weight or personality changes within a documented width condition; verify layout before changing the proportional-to-mono relationship.
category: expressive
status: active
purposes:
- INFORM
- OPERATE
- EXPERIENCE
ambition:
- EXPRESSIVE
source_url: https://www.recursive.design/
relations:
  INSPIRED_BY:
  - FF-SRC-0041
  COMPLEMENTS:
  - FF-TECH-0011
---

# Recursive and stable label extents within selected axes

Arrow Type specifies five axes and matched character widths within the Sans and Mono subfamilies across weight, casualness, slant and cursive.

## Transfer

Size the slot from measured specimen widths in each required script.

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

Arrow Type specimen and documented axes. One preset selection exercised; independent axis effects on text layout remain unverified.

[FF-SRC-0041](../../sources/editorial-type/recursive.md) · [FF-TECH-0011](../../../atlas/typography/measure-variable-font-extents.md)
