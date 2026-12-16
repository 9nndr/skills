---
id: FF-SRC-0035
schema_version: 1
kind: source
title: Aceternity Focus Cards example
summary: The public example uses an active card to make attention in a grid more selective.
category: documentation
status: active
url: https://ui.aceternity.com/components/focus-cards
creator: Aceternity UI
purposes:
- EXPERIENCE
- EXPLORE
ambition:
- EXPRESSIVE
topics:
- gallery
- attention
- hover
accessed_on: '2026-12-03'
license: Published site terms reserve rights except where otherwise stated. Confirm terms for the exact product and component before acquisition.
redistribution: REFERENCE_ONLY
---

# Aceternity Focus Cards example

## Formforge example

```css
.art-grid { display: grid; grid-template-columns: repeat(auto-fit,minmax(min(100%,14rem),1fr)); gap: 1rem; }
.art-grid a {
  color: #F8F8F5; background: #232631;
  padding: .75rem; border: 1px solid #8495A3;
}
.art-grid a:focus-visible { outline: 3px solid #2563CA; outline-offset: 3px; }
```

[Original resource](https://ui.aceternity.com/components/focus-cards)
