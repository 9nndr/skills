---
id: FF-SRC-0056
schema_version: 1
kind: source
title: Vercel Web Interface Guidelines
summary: The guidelines cover optical offsets, stable tabular values, punctuation, anchor offsets and recovery states.
category: documentation
status: active
url: https://vercel.com/design/guidelines
creator: Vercel
purposes:
- OPERATE
- INFORM
ambition:
- PRESERVE
- RESTRAINED
topics:
- focus
- typography
- states
accessed_on: '2026-12-11'
redistribution: REFERENCE_ONLY
---

# Vercel Web Interface Guidelines

## Formforge example

```css
:root { --outline: #1E50B5; --anchor-offset: 5rem; }
:focus-visible {
  outline: 2px solid var(--outline);
  outline-offset: 4px;
}
[id] { scroll-margin-block-start: var(--anchor-offset); }
```

[Original resource](https://vercel.com/design/guidelines)
