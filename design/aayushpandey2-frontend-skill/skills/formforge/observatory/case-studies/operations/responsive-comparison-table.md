---
id: FF-STUDY-0009
schema_version: 1
kind: study
title: USWDS tables and the unit of comparison
summary: Choose horizontal comparison or stacked records by which relationship a narrow layout must preserve.
category: operational
status: active
purposes:
- OPERATE
- INFORM
ambition:
- RESTRAINED
source_url: https://designsystem.digital.gov/components/table/
relations:
  INSPIRED_BY:
  - FF-SRC-0010
  COMPLEMENTS:
  - FF-TECH-0004
---

# USWDS tables and the unit of comparison

USWDS distinguishes horizontally scrollable and stacked table variants with guidance for their use.

## Transfer

Retain table semantics in a named, keyboard-scrollable region.

```html
<div role="region" tabindex="0" aria-label="Monthly allocation comparison" style="overflow:auto">
  <table>
    <caption>Monthly allocations</caption>
    <thead><tr><th scope="col">Team</th><th scope="col">June</th><th scope="col">July</th></tr></thead>
    <tbody><tr><th scope="row">Check-in</th><td>16</td><td>18</td></tr></tbody>
  </table>
</div>
```

USWDS documented variant guidance. No responsive prototype or assistive technology tested.

[FF-SRC-0010](../../sources/operations/uswds.md) · [FF-TECH-0004](../../../atlas/product/controlled-density.md)
