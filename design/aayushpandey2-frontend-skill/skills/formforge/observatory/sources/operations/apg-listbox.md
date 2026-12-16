---
id: FF-SRC-0057
schema_version: 1
kind: source
title: W3C APG listbox pattern
summary: APG distinguishes focus and selection and describes horizontal arrow behavior.
category: documentation
status: active
url: https://www.w3.org/WAI/ARIA/apg/patterns/listbox/
creator: W3C WAI
purposes:
- OPERATE
- INFORM
ambition:
- PRESERVE
- RESTRAINED
topics:
- listbox
- keyboard
accessed_on: '2026-12-11'
redistribution: REFERENCE_ONLY
---

# W3C APG listbox pattern

## Formforge example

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
```

[Original resource](https://www.w3.org/WAI/ARIA/apg/patterns/listbox/) · [FF-TECH-0041](../../../atlas/components/rotary-dial-number-picker.md)
