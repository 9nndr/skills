---
id: FF-SRC-0050
schema_version: 1
kind: source
title: Designing Fluid Interfaces at WWDC18
summary: The WWDC18 transcript describes gestures that respond to redirection and interruption.
category: documentation
status: active
url: https://developer.apple.com/videos/play/wwdc2018/803/
creator: Apple Human Interface Design
purposes:
- EXPERIENCE
- EXPLORE
ambition:
- EXPRESSIVE
- EXPERIMENTAL
topics:
- gesture interruption
- direct manipulation
accessed_on: '2026-12-11'
redistribution: REFERENCE_ONLY
---

# Designing Fluid Interfaces at WWDC18

## Formforge example

```css
.tab { transform: scale(1); }
@media (prefers-reduced-motion: no-preference) {
  .tab { transition: transform 260ms linear(0,.45 18%,1.07 48%,.99 78%,1); }
  .tab:active { transform: scale(.95); }
}
```

[Original resource](https://developer.apple.com/videos/play/wwdc2018/803/)
