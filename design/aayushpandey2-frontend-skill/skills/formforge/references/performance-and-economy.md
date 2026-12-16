# Performance and economy

Reuse native behavior and existing primitives. Measure LCP, INP and CLS using project data or representative devices. Budget images, typography, effects and main-thread work in the busiest state.

```css
.feed-item { content-visibility: auto; contain-intrinsic-block-size: auto 18rem; }
.illustration { contain: layout paint; }
@media (prefers-reduced-motion: no-preference) {
  .badge { transition: transform 150ms, opacity 150ms; }
  .badge:hover { transform: translateY(-2px); opacity: .85; }
}
@font-face {
  font-family: "Interface Sans"; src: url("./inter-latin.woff2") format("woff2");
  font-weight: 100 900; font-display: swap; unicode-range: U+0000-00FF;
}
```

Prefer transform and opacity for repeated motion. Confirm actual compositing in the browser. Paint containment clips overflow, so keep popovers and focus rings outside the contained artwork. Keep critical content visible and reserve dimensions for late assets.

```sh
pyftsubset InterVariable.ttf --unicodes=U+0000-00FF --layout-features='*' --flavor=woff2 --output-file=inter-latin.woff2
```

Keep other script files for the languages the product supports. This SVG subset exports only the used geometry, with its original viewport.

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16">
  <path d="m3 8 3 3 7-7" fill="none" stroke="#145749" stroke-width="2"/>
</svg>
```

Treat external markup as data. Use textContent for untrusted labels and validate URL protocols before assignment.

[Content visibility](https://web.dev/articles/content-visibility) · [Animation performance](https://web.dev/articles/animations-guide) · [Font loading](https://web.dev/articles/font-best-practices) · [fontTools](https://github.com/fonttools/fonttools)
