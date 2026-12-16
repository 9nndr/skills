---
id: FF-STUDY-0007
schema_version: 1
kind: study
title: GOV.UK task lists and actionable-state emphasis
summary: Use plain completion text and reserve a strong status signal for a task that still requires action.
category: operational
status: active
purposes:
- OPERATE
- LEARN
ambition:
- RESTRAINED
source_url: https://design-system.service.gov.uk/components/task-list/
relations:
  INSPIRED_BY:
  - FF-SRC-0008
  COMPLEMENTS:
  - FF-TECH-0004
---

# GOV.UK task lists and actionable-state emphasis

Tag guidance describes a sentence-case treatment and task-list examples pair status with each labeled task.

## Transfer

Name actionability separately from completion.

```html
<ul>
  <li><a href="/steps/address">Enter address</a> <strong>Ready</strong></li>
  <li><span>Choose delivery window</span> <strong>Waiting for address</strong></li>
  <li><a href="/steps/confirmation">Read confirmation</a> <strong>Complete</strong></li>
</ul>
```

GOV.UK task-list examples and tag guidance. No screen-reader or end-to-end service audit.

[FF-SRC-0008](../../sources/operations/govuk.md) · [FF-TECH-0004](../../../atlas/product/controlled-density.md)
