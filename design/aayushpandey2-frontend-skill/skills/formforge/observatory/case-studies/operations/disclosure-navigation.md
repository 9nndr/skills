---
id: FF-STUDY-0008
schema_version: 1
kind: study
title: APG disclosure navigation and focus return
summary: Use a disclosure button for link navigation; distinguish the link tab sequence and Escape return from a mobile modal.
category: operational
status: active
purposes:
- OPERATE
- EXPLORE
ambition:
- RESTRAINED
source_url: https://www.w3.org/WAI/ARIA/apg/patterns/disclosure/examples/disclosure-navigation/
relations:
  INSPIRED_BY:
  - FF-SRC-0009
  COMPLEMENTS:
  - FF-TECH-0022
---

# APG disclosure navigation and focus return

The APG example specifies disclosure buttons with expanded state and an optional arrow-key model.

## Transfer

Use ordinary links inside disclosures.

```html
<nav aria-label="Documentation">
  <details>
    <summary>Installation</summary>
    <ul><li><a href="/docs/install/linux">Linux</a></li><li><a href="/docs/install/mac">macOS</a></li></ul>
  </details>
</nav>
```

Public APG example and scoped keyboard sequence. Screen-reader and modal behavior remain outside the study.

[FF-SRC-0009](../../sources/operations/apg.md) · [FF-TECH-0022](../../../atlas/components/disclosure-variants.md)
