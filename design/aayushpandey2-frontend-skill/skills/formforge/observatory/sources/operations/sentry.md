---
id: FF-SRC-0007
schema_version: 1
kind: source
title: Sentry issue workflow and review states
summary: The public docs define For Review as a subset of Unresolved.
category: documentation
status: active
url: https://docs.sentry.io/product/issues/
creator: Sentry
purposes:
- OPERATE
ambition:
- PRESERVE
- RESTRAINED
topics:
- queue-design
- state-model
- triage
accessed_on: '2026-12-03'
license: Public docs for reference. Screenshots, platform brand and source each require separate permission review.
redistribution: REFERENCE_ONLY
---

# Sentry issue workflow and review states

## Formforge example

```html
<article>
  <h2>Timeout while saving</h2>
  <dl><dt>Lifecycle</dt><dd>Unresolved</dd><dt>Review</dt><dd>Awaiting assignment</dd><dt>Events</dt><dd>18</dd></dl>
  <a href="/events/save-timeout">Inspect save-timeout events</a>
</article>
```

[Original resource](https://docs.sentry.io/product/issues/) · [FF-TECH-0004](../../../atlas/product/controlled-density.md)
