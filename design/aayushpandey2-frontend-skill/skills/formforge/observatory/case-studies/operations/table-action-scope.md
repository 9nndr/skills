---
id: FF-STUDY-0004
schema_version: 1
kind: study
title: Carbon table actions and selection scope
summary: Assign search, selection and row actions to distinct scopes, and define behavior when filtering hides selected records.
category: operational
status: active
purposes:
- OPERATE
ambition:
- RESTRAINED
source_url: https://www.carbondesignsystem.com/building-blocks/core/components/data-table/guidelines
relations:
  INSPIRED_BY:
  - FF-SRC-0005
  COMPLEMENTS:
  - FF-TECH-0004
---

# Carbon table actions and selection scope

The toolbar groups view controls and takes over batch actions during selection; the pattern suppresses inline actions in batch mode.

## Transfer

Keep status and next action visible when notes are closed.

```html
<section aria-label="Triage">
  <details>
    <summary><strong>Receipt 71</strong> <span>Awaiting verification</span></summary>
    <p>Warehouse staff uploaded a scan at 09:20.</p><a href="/receipts/71">Verify receipt</a>
  </details>
  <details>
    <summary><strong>Receipt 72</strong> <span>Needs replacement scan</span></summary>
    <p>Page 2 is unreadable.</p><a href="/receipts/72">Request replacement</a>
  </details>
</section>
```

Publisher pattern and exercised sandboxed batch-action demo. Filter persistence and focus restoration remain open.

[FF-SRC-0005](../../sources/operations/carbon.md) · [FF-TECH-0004](../../../atlas/product/controlled-density.md)
