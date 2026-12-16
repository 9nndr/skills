---
id: FF-SRC-0032
schema_version: 1
kind: source
title: GSAP ScrollTrigger playback and pinning
summary: The docs distinguish toggle-based triggering, direct or smoothed scrubbing, pinning and snapping.
category: documentation
status: active
url: https://gsap.com/docs/v3/Plugins/ScrollTrigger/
creator: GSAP
purposes:
- EXPERIENCE
- INFORM
ambition:
- EXPRESSIVE
- EXPERIMENTAL
topics:
- scroll-motion
- pinning
- scrubbing
accessed_on: '2026-12-03'
license: Library distribution and individual demo assets have separate terms. No library or code was added.
redistribution: REFERENCE_ONLY
---

# GSAP ScrollTrigger playback and pinning

## Formforge example

```css
.chapter { display: grid; gap: 1rem; }
@media (min-width: 48rem) and (min-height: 38rem) {
  .chapter { grid-template-columns: 3fr 2fr; align-items: start; }
  .chapter figure { position: sticky; inset-block-start: 1rem; }
}
```

[Original resource](https://gsap.com/docs/v3/Plugins/ScrollTrigger/)
