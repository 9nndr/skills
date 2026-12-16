---
id: FF-TECH-0062
schema_version: 1
kind: technique
title: "Detent snap mechanical step"
summary: "A short monotonic step settles a hardware lever into a visibly labeled detent."
category: motion
entry_type: technique
taste_theme: "T02 Industrial"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "A mode change has a fixed set of mechanical positions."
- "The transition helps correlate the control and readout."
avoid_when:
- "A delayed animation would block successive toggles."
- "A spring bounce would suggest an unreliable lock."
parameters:
- 'Fixed: The system state updates immediately on activation.'
- 'Variable: Use a 90ms monotonic deceleration with no overshoot.'
- 'Fallback: Place the lever directly into its settled state under reduced motion.'
responsive: "390px: use a compact horizontal marked step with the value below. 1440px: align the lever detent with the value on an instrument scale."
purposes: [OPERATE, LEARN]
ambition: [RESTRAINED, EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [COMPONENT, SECTION]
technical_complexity: simple
visual_complexity: moderate
source_url: https://teenage.engineering/products/op-1
relations:
  INSPIRED_BY:
  - FF-SRC-0023
---

# Detent snap mechanical step

## Mechanism

```css
.lever { background: #E6E7E2; color: #18181B;
  --angle: -30deg;
  display: inline-grid; place-items: center;
}
.lever[aria-pressed="true"] { --angle: 30deg; }
.lever::before { content: ""; block-size: 1.4rem; inline-size: .35rem; background: currentColor; rotate: var(--angle); transform-origin: bottom; }
@media (prefers-reduced-motion: no-preference) {
  .lever::before { transition: rotate 160ms steps(3, jump-end); }
}
```

## Verify

Preserve the written detent position in every motion setting.

## Sources

[FF-SRC-0023](../../observatory/sources/brand-objects/te-product.md)
