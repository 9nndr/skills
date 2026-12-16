---
id: FF-SRC-0010
schema_version: 1
kind: source
title: USWDS table variant guidance
summary: The guidance separates scrollable tables for numerical comparisons from stacked tables for directory-like rows.
category: documentation
status: active
url: https://designsystem.digital.gov/components/table/
creator: U.S. General Services Administration
purposes:
- OPERATE
- INFORM
ambition:
- PRESERVE
- RESTRAINED
topics:
- tables
- responsive
- density
accessed_on: '2026-12-03'
license: Government provenance does not clear every linked logo, illustration or third-party component. No material is bundled.
redistribution: REFERENCE_ONLY
---

# USWDS table variant guidance

## Formforge example

```html
<div role="region" tabindex="0" aria-label="Intake comparison" style="overflow:auto">
  <table>
    <caption>Intake by branch</caption>
    <thead><tr><th scope="col">Branch</th><th scope="col">Received</th><th scope="col">Processed</th></tr></thead>
    <tbody><tr><th scope="row">East</th><td>22</td><td>18</td></tr></tbody>
  </table>
</div>
```

[Original resource](https://designsystem.digital.gov/components/table/) · [FF-TECH-0015](../../../atlas/composition/local-evidence-and-caveat.md)
