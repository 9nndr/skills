# Layout and CSS

Start with DOM reading order. Use intrinsic tracks and opt into wider composition when the component has room.

```css
.board { container: board / inline-size; }
.rows { display: grid; grid-template-columns: minmax(0, 1fr) minmax(5ch, auto); }
.row { display: grid; grid-column: 1 / -1; grid-template-columns: minmax(0, 1fr) auto; }
@supports (grid-template-columns: subgrid) {
  .row { grid-template-columns: subgrid; }
}
.row > * { min-inline-size: 0; overflow-wrap: anywhere; }
.board img { display: block; max-inline-size: 100%; block-size: auto; }
.board h2 { font-size: clamp(1.4rem, 1rem + 2vi, 3rem); }
@container board (inline-size > 36rem) {
  .rows { gap: .75rem 2rem; }
}
```

Use grid for track relationships and flex for one-dimensional flow. Set intrinsic image dimensions in HTML. Preserve a visible reading spine at 320 CSS px and 200% zoom. Scroll a dense comparison table within its own labeled region.

[Every Layout](https://every-layout.dev/) · [Ahmad Shadeed](https://ishadeed.com/) · [CSS Grid Level 2](https://www.w3.org/TR/css-grid-2/)
