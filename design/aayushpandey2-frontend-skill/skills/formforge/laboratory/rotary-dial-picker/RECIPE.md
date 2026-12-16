---
id: FF-REC-0010
schema_version: 1
kind: recipe
title: "Rotary wheel number picker"
summary: "Pick one frame rate on a scroll-snap dial with selected and neighboring tick states."
source_url: https://www.w3.org/TR/css-scroll-snap-1/
compatibility: "CSS scroll snap and inline JavaScript, with a native select baseline."
files:
- demo.html
- style.css
entrypoint: demo.html
license: MIT
relations:
  COMPLEMENTS:
  - FF-TECH-0041
---

# Rotary wheel number picker

Open [demo.html](demo.html) directly and adapt [style.css](style.css) to the project. Try both endpoints with Home and End. Scroll and tap the dial, then disable JavaScript to exercise the native select.

## Key Syntax

```css
.wheel { display: flex; overflow-x: auto; scroll-snap-type: x mandatory; }
.wheel > [role="option"] { flex: 0 0 4rem; scroll-snap-align: center; }
.wheel::before, .wheel::after { content: ""; flex: 0 0 calc(50% - 2rem); }
```

## Verify

Check both endpoints, arrow selection, tap, touch or trackpad scrolling, and the active descendant after resizing.

## Related knowledge

- [FF-TECH-0041](../../atlas/components/rotary-dial-number-picker.md)

[Original resource](https://www.w3.org/TR/css-scroll-snap-1/)
