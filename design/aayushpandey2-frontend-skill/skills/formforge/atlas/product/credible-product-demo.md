---
id: FF-TECH-0003
schema_version: 1
kind: technique
title: Credible product demonstration
summary: Use a populated example of one workflow to make a product’s value legible.
category: product
entry_type: technique
taste_theme: "T01 Swiss"
status: active
compatibility: Works with native HTML and CSS. Integrate with approved project tokens.
select_when:
- The visitor needs to understand a concrete product action.
avoid_when:
- The fixture may expose personal, proprietary or unapproved data.
parameters:
- 'Fixed: The representative task, real vocabulary and populated outcome stay together.'
- 'Variable: Vary the specimen crop, track spans and one emphasis color.'
- 'Fallback: Use a labeled static specimen and visible outcome text.'
responsive: "390px: stack the record and its properties. 1440px: align the example and proof to a shared modular edge."
purposes:
- PERSUADE
- INFORM
ambition:
- RESTRAINED
- EXPRESSIVE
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
source_url: https://linear.app/
relations:
  INSPIRED_BY:
  - FF-STUDY-0002
  - FF-SRC-0002
  COMPLEMENTS:
  - FF-TECH-0004
---

# Credible product demonstration

## Mechanism

```html
<article aria-labelledby="sample">
  <h2 id="sample">Example issue · Replace filter</h2>
  <dl><dt>Status</dt><dd>Ready for review</dd><dt>Owner</dt><dd>Workshop</dd></dl>
  <details>
    <summary>Show activity</summary>
    <ol><li>09:12 · Filter fitted</li><li>09:38 · Pressure verified</li></ol>
  </details>
</article>
<style>article[aria-labelledby="sample"] { background: #FAF9F6; color: #111111; }</style>
```

## Verify

Show one populated workflow with sample data and a way to inspect its details.

## Sources

[FF-SRC-0002](../../observatory/sources/operations/linear-home.md) · [FF-STUDY-0002](../../observatory/case-studies/operations/linear-issue-hierarchy.md) · [FF-TECH-0004](controlled-density.md)
