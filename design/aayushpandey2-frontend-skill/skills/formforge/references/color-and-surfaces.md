# Color and surfaces

Test text, controls and focus against the adjacent surface in each theme. Composite translucent layers over their lightest and darkest reachable backdrops before measuring.

```css
:root {
  color-scheme: dark;
  --bg: #101418;
  --raised: #252A30;
  --text: #F2F5F7;
  --accent: #5EEAD4;
  --cool-300: oklch(0.80 0.05 208);
  --cool-500: oklch(0.64 0.09 208);
  --cool-700: oklch(0.42 0.07 208);
  --border: oklch(0.64 0.024 243);
}
.panel { background: var(--bg); color: var(--text); }
.panel:hover { background: var(--raised); }
@supports (color: oklch(from #101418 calc(l + 0.08) c h)) {
  .panel:hover { background: oklch(from var(--bg) calc(l + 0.08) c h); }
}
@media (color-gamut: p3) {
  @supports (color: color(display-p3 0.34 0.90 0.77)) {
    :root { --accent: color(display-p3 0.34 0.90 0.77); }
  }
}
.panel :focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; }
```

| Pair | sRGB contrast |
| --- | ---: |
| #F2F5F7 on #101418 | 16.89:1 |
| #F2F5F7 on #252A30 | 13.20:1 |
| #5EEAD4 on #252A30 | 9.77:1 |

AA thresholds are 4.5:1 for normal text, 3:1 for large text, and 3:1 for applicable control boundaries and graphics. Reserve tints for states with a text or shape signal. Separate elevation with a boundary and one light direction.

[OKLCH picker](https://oklch.com/) · [Open Props](https://open-props.style/) · [WCAG 2.2](https://www.w3.org/TR/WCAG22/)
