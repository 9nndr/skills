---
id: FF-TECH-0081
schema_version: 1
kind: technique
title: "Concierge booking atelier"
summary: "A restrained reservation flow pairs each decision with a clear date, price and booking summary."
category: product
entry_type: pattern
taste_theme: "T06 Editorial Luxury"
status: active
compatibility: "Native HTML and CSS with optional local JavaScript."
select_when:
- "A small number of interdependent choices leads to a reservation."
- "The product can present truthful availability and fees."
avoid_when:
- "An image or transition hides required terms."
- "Users need rapid bulk selection over many availability rows."
parameters:
- 'Fixed: The complete price, date and cancellation terms stay available before confirmation.'
- 'Variable: Use a quiet serif title, generous gutters and one low-glare accent.'
- 'Fallback: Use standard fieldsets and a static review screen with all terms visible.'
responsive: "390px: show a short step form followed by a compact booking summary. 1440px: pin the review summary alongside the step form without covering focus."
purposes: [OPERATE, PERSUADE]
ambition: [RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SURFACE]
technical_complexity: moderate
visual_complexity: moderate
source_url: https://design-system.service.gov.uk/components/task-list/
relations:
  IMPLEMENTED_BY:
  - FF-REC-0002
  INSPIRED_BY:
  - FF-SRC-0008
---

# Concierge booking atelier

## Mechanism

```html
<form action="/booking/review" method="get">
  <label>Arrival <input name="arrival" type="date" required></label>
  <label>Guests <input name="guests" type="number" min="1" max="6" required></label>
  <section aria-labelledby="price-title">
    <h2 id="price-title">Reservation estimate</h2>
    <p>Garden room · £120 per night, including taxes.</p>
  </section>
  <button>Review reservation</button>
</form>
<style>form[action="/booking/review"] { background: #0E0D0C; color: #F2ECE1; }</style>
```

## Verify

Keep the summary beside the action and validate the held price at checkout.

## Sources

[FF-SRC-0008](../../observatory/sources/operations/govuk.md) · [FF-REC-0002](../../laboratory/operational-queue/RECIPE.md)
