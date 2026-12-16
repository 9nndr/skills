---
id: FF-TECH-0014
schema_version: 1
kind: technique
title: Object index and direct lookup
summary: Pair an optional visual jacket with usable names, stable record IDs and a single destination per object.
category: composition
entry_type: technique
taste_theme: "T02 Industrial"
status: active
compatibility: Works with existing records and conceptually separate subject and format fields. Use ordinary links for durable destinations.
select_when:
- Some visitors browse by subject or appearance while others arrive with an exact object name or ID.
- One collection supports both a guided narrative and direct record navigation.
avoid_when:
- The underlying record lacks a stable identifier and cannot support durable links.
- An image-only gallery would conceal names, identities or primary routes when media fails.
parameters:
- 'Fixed: Keep canonical name, accession, destination and return route visible.'
- 'Variable: Vary feature order, illustration proportion, crop and subject grouping.'
- 'Fallback: Keep the same record links and explicit formats in a plain index without media or script.'
responsive: "390px: stack direct text links with formats. 1440px: align specimen jackets beside explicit lookup fields."
purposes: [EXPLORE, INFORM, LEARN]
ambition: [PRESERVE, RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, EXTEND, ADAPT]
scope: [SECTION, SURFACE, FLOW]
technical_complexity: moderate
visual_complexity: moderate
source_url: https://www.rijksmuseum.nl/en/collection
relations:
  INSPIRED_BY:
  - FF-STUDY-0010
  - FF-STUDY-0013
  - FF-STUDY-0014
  - FF-SRC-0018
---

# Object index and direct lookup

## Mechanism

```html
<form action="/collection" method="get" role="search">
  <label>Object name or catalog ID <input type="search" name="q"></label>
  <button>Find object</button>
</form>
<ul class="catalog">
  <li><a href="/collection/PL-014"><strong>Survey plate</strong> <span>PL-014</span></a></li>
  <li><a href="/collection/PL-021"><strong>Corner proof</strong> <span>PL-021</span></a></li>
</ul>
<style>form[role="search"] { background: #E6E7E2; color: #18181B; }</style>
```

## Verify

Make object names and stable catalogue IDs searchable.

## Sources

[FF-SRC-0018](../../observatory/sources/editorial-type/rijks.md) · [Object-first catalog](../../observatory/case-studies/editorial/object-first-catalog.md) · [Browse and exact lookup](../../observatory/case-studies/editorial/browse-and-exact-lookup.md) · [Editorial topic and format](../../observatory/case-studies/editorial/topic-and-editorial-format.md)
