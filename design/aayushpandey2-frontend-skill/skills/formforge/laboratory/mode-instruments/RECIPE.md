---
id: FF-REC-0006
schema_version: 1
kind: recipe
title: "Three sampler gate positions"
summary: "Compare three gate states and try switches, segmented controls and action feedback."
source_url: https://www.w3.org/TR/css-transforms-1/
compatibility: "Self-contained HTML and CSS with a static baseline."
files:
- demo.html
- style.css
- ../examples.css
entrypoint: demo.html
license: MIT
relations:
  COMPLEMENTS:
  - FF-TECH-0018
---

# Three sampler gate positions

Open [demo.html](demo.html) directly. Adapt [style.css](style.css) to the existing design system. The three names and captions stand alone when decorative geometry is absent. Compare all three captions and the gate angles at narrow and wide sizes and with forced colors.

The additional examples share [base styles](../examples.css).

## Key Syntax

```css
.instrument { position: relative; aspect-ratio: 1; border-radius: 50%; background: #E2E9ED; }
.instrument::after {
  content: ""; position: absolute; left: 14%; top: 45%; inline-size: 72%; block-size: 12%;
  background: currentColor; border-radius: 100vmax; transform: rotate(var(--position));
}
.open { --position: 90deg; }
.meter { --position: 40deg; }
.sealed { --position: 0deg; }
```

## Verify

Compare the labeled silhouettes. Change the view density with arrows, activate the switch with Space, and test busy and reset states.

## Related knowledge

- [FF-TECH-0018](../../atlas/objects/serial-instrument-silhouettes.md)

[Original resource](https://www.w3.org/TR/css-transforms-1/)
