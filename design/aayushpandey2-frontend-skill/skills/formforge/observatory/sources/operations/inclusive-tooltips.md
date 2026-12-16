---
id: FF-SRC-0058
schema_version: 1
kind: source
title: Inclusive Components on tooltips and toggletips
summary: The article distinguishes supplementary tooltip text from information a control deliberately discloses.
category: documentation
status: active
url: https://inclusive-components.design/tooltips-toggletips/
creator: Heydon Pickering
purposes:
- OPERATE
- INFORM
ambition:
- PRESERVE
- RESTRAINED
topics:
- tooltip
- disclosure
accessed_on: '2026-12-11'
redistribution: REFERENCE_ONLY
---

# Inclusive Components on tooltips and toggletips

## Formforge example

```html
<p>Stone samples came from the north slope.
  <button type="button" popovertarget="note-1" aria-label="Source note 1">1</button>
  <a href="#references">References</a>
</p>
<aside id="note-1" popover aria-label="Source note 1">
  <p>Field log, 17 June, north transect.</p>
</aside>
<section id="references"><h2>References</h2><p>Field log, 17 June.</p></section>
```

[Original resource](https://inclusive-components.design/tooltips-toggletips/) · [FF-TECH-0042](../../../atlas/components/margin-footnote-popover.md)
