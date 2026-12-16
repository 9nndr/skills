---
id: FF-SRC-0009
schema_version: 1
kind: source
title: APG disclosure navigation example
summary: The public example represents navigation links through disclosure buttons, with aria-expanded and optional arrow-key support.
category: specification
status: active
url: https://www.w3.org/WAI/ARIA/apg/patterns/disclosure/examples/disclosure-navigation/
creator: W3C WAI-ARIA Authoring Practices
purposes:
- OPERATE
- EXPLORE
ambition:
- PRESERVE
- RESTRAINED
topics:
- navigation
- keyboard
- disclosure
accessed_on: '2026-12-03'
license: W3C material inspected as guidance. No source copied or public branding used.
redistribution: REFERENCE_ONLY
---

# APG disclosure navigation example

## Formforge example

```html
<details>
  <summary>Delivery notes</summary>
  <p>Collection closes at 16:00.</p>
</details>
<a href="/deliveries">All deliveries</a>
<dialog id="confirm" aria-labelledby="confirm-title">
  <h2 id="confirm-title">Confirm delivery?</h2>
  <form method="dialog"><button autofocus>Keep editing</button></form>
</dialog>
```

[Original resource](https://www.w3.org/WAI/ARIA/apg/patterns/disclosure/examples/disclosure-navigation/) · [FF-TECH-0022](../../../atlas/components/disclosure-variants.md)
