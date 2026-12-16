---
id: FF-TECH-0004
schema_version: 1
kind: technique
title: Controlled information density
summary: Keep triage facts in each row and move investigation detail into a predictable disclosure.
category: product
entry_type: technique
taste_theme: "T05 Dark Telemetry"
status: active
compatibility: Works with native HTML and CSS. Integrate with approved project tokens.
select_when:
- Users scan several similar items to decide which needs attention first.
avoid_when:
- The hidden content is needed to decide whether to open the row.
parameters:
- 'Fixed: Record titles, actionable states and focus order stay visible.'
- 'Variable: Adjust row spacing, compactness and secondary field wrapping within measured target sizes.'
- 'Fallback: Use a simple stacked row and native inline disclosure for detail.'
responsive: "390px: move metadata under each title. 1440px: align state and timestamp as stable columns."
purposes:
- OPERATE
- EXPLORE
ambition:
- PRESERVE
- RESTRAINED
intents:
- CREATE
- REDESIGN
- REFINE
- EXPLORE
- ADAPT
scope:
- SECTION
- SURFACE
technical_complexity: moderate
visual_complexity: moderate
source_url: https://www.carbondesignsystem.com/building-blocks/core/components/data-table/guidelines
relations:
  INSPIRED_BY:
  - FF-STUDY-0002
  - FF-SRC-0005
  IMPLEMENTED_BY:
  - FF-REC-0002
  COMPLEMENTS:
  - FF-TECH-0003
---

# Controlled information density

## Mechanism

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
<style>section[aria-label="Triage"] { background: #09090B; color: #F4F4F5; }</style>
```

## Verify

Keep status and next action visible when notes are closed.

## Sources

[FF-SRC-0005](../../observatory/sources/operations/carbon.md) · [FF-STUDY-0002](../../observatory/case-studies/operations/linear-issue-hierarchy.md) · [FF-REC-0002](../../laboratory/operational-queue/RECIPE.md) · [FF-TECH-0003](credible-product-demo.md)
