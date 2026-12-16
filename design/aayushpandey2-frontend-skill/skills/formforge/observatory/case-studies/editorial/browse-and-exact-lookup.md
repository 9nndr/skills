---
id: FF-STUDY-0014
schema_version: 1
kind: study
title: Rijksmuseum and two paths into one collection
summary: Pair exact lookup with task-led exploration and preserve object identity between the landing view and item page.
category: expressive
status: active
purposes:
- EXPLORE
- LEARN
ambition:
- EXPRESSIVE
source_url: https://www.rijksmuseum.nl/en/collection
relations:
  INSPIRED_BY:
  - FF-SRC-0018
  COMPLEMENTS:
  - FF-TECH-0014
---

# Rijksmuseum and two paths into one collection

Collection labels expose separate discovery tasks.

## Transfer

Make object names and stable catalogue IDs searchable.

```html
<form action="/collection" method="get" role="search">
  <label>Object name or catalog ID <input type="search" name="q"></label>
  <button>Find object</button>
</form>
<ul class="catalog">
  <li><a href="/collection/PL-014"><strong>Survey plate</strong> <span>PL-014</span></a></li>
  <li><a href="/collection/PL-021"><strong>Corner proof</strong> <span>PL-021</span></a></li>
</ul>
```

Collection entry with a scoped narrow capture. Consent overlay and missing item-route interaction limit claims.

[FF-SRC-0018](../../sources/editorial-type/rijks.md) · [FF-TECH-0014](../../../atlas/composition/object-index-and-direct-lookup.md)
