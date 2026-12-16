---
id: FF-STUDY-0010
schema_version: 1
kind: study
title: Stripe Press and the object-first catalog
summary: Separate shelf position, stable bibliographic identity and edition metadata so visitors can browse visually or arrive at a specific item.
category: expressive
status: active
purposes:
- EXPLORE
- INFORM
ambition:
- EXPRESSIVE
source_url: https://stripe.press/
relations:
  INSPIRED_BY:
  - FF-SRC-0014
  COMPLEMENTS:
  - FF-TECH-0014
---

# Stripe Press and the object-first catalog

The book route supplies identity, description and format information while the publisher groups multimedia separately.

## Transfer

Let readers browse by object and search by name or identifier.

```html
<form action="/volumes" method="get"><label>Title or ID <input type="search" name="q"></label><button>Find volume</button></form>
<ul><li><a href="/volumes/92"><strong>Survey notebook</strong> <span>Vol. 92</span></a></li>
<li><a href="/volumes/94"><strong>Shoreline plates</strong> <span>Vol. 94</span></a></li></ul>
```

Desktop shelf and one narrow book route. Complete responsive catalog reflow and cover controls remain unverified.

[FF-SRC-0014](../../sources/editorial-type/stripe.md) · [FF-TECH-0014](../../../atlas/composition/object-index-and-direct-lookup.md)
