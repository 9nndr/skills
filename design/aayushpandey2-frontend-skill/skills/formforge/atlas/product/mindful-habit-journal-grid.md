---
id: FF-TECH-0082
schema_version: 1
kind: technique
title: "Mindful habit journal grid"
summary: "A warm weekly journal records habits through gentle fills, readable labels and non-punitive summaries."
category: product
entry_type: pattern
taste_theme: "T07 Botanical"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "Users review their own small set of recurring habits."
- "Missing data should be distinguishable from a deliberate rest day."
avoid_when:
- "The interface rewards shame-based streak pressure."
- "Color alone would represent completion."
parameters:
- 'Fixed: The date, action and saved state are always available together.'
- 'Variable: Use sage for noted, clay for rest and a neutral unrecorded state.'
- 'Fallback: Use plain checkboxes and visible words with no fill in forced colors.'
responsive: "390px: show days as stacked groups with readable touch targets. 1440px: use a seven-day Grid or table with stable labels and concise weekly totals."
purposes: [OPERATE, INFORM, EXPERIENCE]
ambition: [RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SURFACE]
technical_complexity: simple
visual_complexity: moderate
source_url: https://design-system.service.gov.uk/components/task-list/
relations:
  INSPIRED_BY:
  - FF-SRC-0008
---

# Mindful habit journal grid

## Mechanism

```html
<form action="/journal" method="post">
  <fieldset><legend>Walk · Week of 8 June</legend>
    <label><input type="checkbox" name="day" value="mon"> Monday</label>
    <label><input type="checkbox" name="day" value="tue"> Tuesday</label>
    <label><input type="checkbox" name="day" value="wed"> Wednesday</label>
  </fieldset>
  <button>Save journal</button>
</form>
<style>form[action="/journal"] { background: #F4F1EA; color: #2C352D; }</style>
```

## Verify

Offer explicit names for each day and keep missed days neutral.

## Sources

[FF-SRC-0008](../../observatory/sources/operations/govuk.md)
