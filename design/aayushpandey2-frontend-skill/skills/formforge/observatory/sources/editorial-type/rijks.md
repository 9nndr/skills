---
id: FF-SRC-0018
schema_version: 1
kind: source
title: Rijksmuseum collection entry
summary: The collection entry offers task-oriented ways into its holdings, including exploring artworks and arranging artworks.
category: website
status: active
url: https://www.rijksmuseum.nl/en/collection
creator: Rijksmuseum
purposes:
- EXPLORE
- LEARN
- INFORM
ambition:
- RESTRAINED
- EXPRESSIVE
topics:
- archive
- discovery
- art-objects
accessed_on: '2026-12-03'
license: An artwork’s status, photographic reproduction terms and Rijksmuseum brand material are distinct. No artwork acquired.
redistribution: REFERENCE_ONLY
---

# Rijksmuseum collection entry

## Formforge example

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

[Original resource](https://www.rijksmuseum.nl/en/collection) · [FF-TECH-0014](../../../atlas/composition/object-index-and-direct-lookup.md)
