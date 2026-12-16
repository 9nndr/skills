---
id: FF-TECH-0022
schema_version: 1
kind: technique
title: Disclosure variants
summary: Choose inline detail, a navigable destination or a dialog from task scope and focus
  ownership.
category: components
entry_type: component
taste_theme: "T01 Swiss"
status: active
compatibility: Adapt to approved project patterns and assets. Keep a text and native fallback.
select_when:
- A collection or queue needs optional detail while preserving a predictable interaction contract.
avoid_when:
- A generic click target would obscure whether it opens details, changes view or leaves the
  current context.
parameters:
- 'Fixed: The trigger retains its accessible name and a clear return target.'
- 'Variable: Select native disclosure, link or dialog according to task scope and focus ownership.'
- 'Fallback: Use a full in-flow detail or a named link when enhancement is unnecessary or unavailable.'
responsive: "390px: favor an inline reading sequence or a deliberate full-width dialog. 1440px: keep inline detail aligned to its owner’s column."
purposes:
- OPERATE
- EXPLORE
- LEARN
ambition:
- PRESERVE
- RESTRAINED
intents:
- CREATE
- REDESIGN
- REFINE
- ADAPT
scope:
- COMPONENT
- SECTION
- SURFACE
technical_complexity: moderate
visual_complexity: moderate
source_url: https://www.w3.org/WAI/ARIA/apg/patterns/disclosure/examples/disclosure-navigation/
relations:
  INSPIRED_BY:
  - FF-STUDY-0008
  - FF-STUDY-0028
  - FF-SRC-0009
  IMPLEMENTED_BY:
  - FF-REC-0009
  - FF-REC-0002
---

# Disclosure variants

## Mechanism

```html
<details>
  <summary>Delivery notes</summary>
  <p>Collection closes at 16:00.</p>
</details>
<a href="/deliveries">All deliveries</a>
<button id="review-delivery" type="button">Review delivery</button>
<dialog id="confirm" aria-labelledby="confirm-title">
  <h2 id="confirm-title">Confirm delivery?</h2>
  <form method="dialog">
    <button value="edit" autofocus>Keep editing</button> <button value="approve">Confirm</button>
  </form>
</dialog>
<script>
document.querySelector('#review-delivery').onclick = () => document.querySelector('#confirm').showModal();
</script>
<style>#confirm { background: #FAF9F6; color: #111111; }</style>
```

## Verify

Choose native details for inline context, a link for a destination and a dialog for a blocking decision.

## Sources

[FF-SRC-0009](../../observatory/sources/operations/apg.md) · [FF-STUDY-0008](../../observatory/case-studies/operations/disclosure-navigation.md) · [FF-STUDY-0028](../../observatory/case-studies/motion/layered-collection-identity.md) · [FF-REC-0002](../../laboratory/operational-queue/RECIPE.md) · [FF-REC-0009](../../laboratory/spotlight-bento/RECIPE.md)
