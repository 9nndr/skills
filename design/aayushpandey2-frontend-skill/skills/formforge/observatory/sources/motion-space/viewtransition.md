---
id: FF-SRC-0033
schema_version: 1
kind: source
title: MDN View Transition API guide
summary: MDN distinguishes transitions within the same document from those between documents.
category: documentation
status: active
url: https://developer.mozilla.org/en-US/docs/Web/API/View_Transition_API
creator: MDN contributors
purposes:
- OPERATE
- EXPERIENCE
ambition:
- RESTRAINED
- EXPRESSIVE
topics:
- state-transitions
- continuity
- progressive-enhancement
accessed_on: '2026-12-03'
license: Documentation and code examples have their own terms. No sample code reused.
redistribution: REFERENCE_ONLY
---

# MDN View Transition API guide

## Formforge example

```css
@media (prefers-reduced-motion: reduce) {
  ::view-transition-group(*) { animation-duration: 0s; }
  ::view-transition-old(*), ::view-transition-new(*) { animation: none; }
}
.article-art { view-transition-name: article-art; }
```

[Original resource](https://developer.mozilla.org/en-US/docs/Web/API/View_Transition_API)
