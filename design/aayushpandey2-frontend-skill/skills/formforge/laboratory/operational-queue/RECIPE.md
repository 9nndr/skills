---
id: FF-REC-0002
schema_version: 1
kind: recipe
title: "Operational disclosure queue"
summary: "Review disclosures, filter a comparison table and preview a form with native validation."
source_url: https://html.spec.whatwg.org/multipage/interactive-elements.html#the-details-element
compatibility: "Native details and summary. No framework dependencies."
files:
- demo.html
- style.css
- ../examples.css
- controls.js
entrypoint: demo.html
license: MIT
relations:
  COMPLEMENTS:
  - FF-TECH-0004
---

# Operational disclosure queue

Open [demo.html](demo.html) directly. Adopt [style.css](style.css) selectively.
Map labels and states to actual approved data. The example contains fictional records.
Use the project's existing disclosure if it meets the interaction contract. Avoid
putting buttons inside summary. A visible focus ring and textual states supplement
color. Narrow layouts stack owner metadata and preserve each record’s title and state.

The additional examples share [base styles](../examples.css). The [controls](controls.js) add keyboard and pointer behavior.

## Key Syntax

```html
<details>
  <summary><strong>Intake review</strong> <span>Needs a decision</span></summary>
  <p>Verify the receipt before assigning an owner.</p>
</details>
```

## Verify

Open a record, sort hours, filter to an empty result, clear the filter, and validate a review request. Verify that data and disclosure content remain readable without JavaScript.

## Related knowledge

- COMPLEMENTS [FF-TECH-0004](../../atlas/product/controlled-density.md).

[Original resource](https://html.spec.whatwg.org/multipage/interactive-elements.html#the-details-element)
