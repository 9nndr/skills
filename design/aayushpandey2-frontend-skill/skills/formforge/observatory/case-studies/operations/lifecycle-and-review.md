---
id: FF-STUDY-0006
schema_version: 1
kind: study
title: Sentry lifecycle and review populations
summary: Expose review work as a subset of unresolved work and distinguish recurrence from lifecycle and forecast-based escalation.
category: operational
status: active
purposes:
- OPERATE
ambition:
- RESTRAINED
source_url: https://docs.sentry.io/product/issues/
relations:
  INSPIRED_BY:
  - FF-SRC-0007
  COMPLEMENTS:
  - FF-TECH-0004
---

# Sentry lifecycle and review populations

For Review is a subset of Unresolved, and regression refers to recurrence after resolution.

## Transfer

Expose lifecycle and review outcomes as independently named facts.

```html
<article>
  <h2>Import failed</h2>
  <dl><dt>Lifecycle</dt><dd>Recurring</dd><dt>Review</dt><dd>Needs owner</dd></dl>
  <a href="/reviews/import">Open review</a>
</article>
```

Publisher workflow documentation. Authenticated filters and triage behavior unverified.

[FF-SRC-0007](../../sources/operations/sentry.md) · [FF-TECH-0004](../../../atlas/product/controlled-density.md)
