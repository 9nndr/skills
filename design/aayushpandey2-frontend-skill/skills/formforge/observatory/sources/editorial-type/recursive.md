---
id: FF-SRC-0041
schema_version: 1
kind: source
title: Recursive Sans and Mono specimen
summary: The official specimen identifies five axes including Casual and Monospace.
category: specimen
status: active
url: https://www.recursive.design/
creator: Arrow Type, with typeface by Stephen Nixon
purposes:
- INFORM
- EXPERIENCE
- LEARN
ambition:
- RESTRAINED
- EXPRESSIVE
topics:
- typography
- variable-fonts
- layout-stability
accessed_on: '2026-12-03'
license: No font binary bundled. Validate the exact font and its license notice before redistribution.
redistribution: REFERENCE_ONLY
---

# Recursive Sans and Mono specimen

## Formforge example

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

[Original resource](https://www.recursive.design/) · [FF-TECH-0011](../../../atlas/typography/measure-variable-font-extents.md)
