# Motion and interactions

Build the settled state first. Use one cue for input acknowledgment, orientation or continuity. Keep repeated input interruptible and always keep keyboard controls visible.

```css
:root { --spring: linear(0, .32 12%, .8 25%, 1.07 45%, 1.028 60%, .99 80%, 1); }
.panel:popover-open { opacity: 1; translate: 0 0; }
@media (prefers-reduced-motion: no-preference) {
  .control { transition: scale 360ms var(--spring); }
  .control:active { scale: .96; }
  .panel:popover-open { transition: opacity .16s ease-out, translate .16s ease-out; }
  @starting-style {
    .panel:popover-open { opacity: 0; translate: 0 .35rem; }
  }
  @supports (view-timeline: --plate block) and (animation-range: entry 0% cover 45%) {
    .plate { view-timeline: --plate block; }
    .plate img {
      animation: plate-enter auto linear both;
      animation-timeline: --plate;
      animation-range: entry 0% cover 45%;
    }
    @keyframes plate-enter { from { transform: scale(.96); } to { transform: scale(1); } }
  }
}
@media (prefers-reduced-motion: reduce) {
  html { scroll-behavior: auto; }
  .control, .panel, .plate img { animation: none; transition: none; }
}
```

Place animation on noninteractive media where possible. When a moving control is essential, preserve its hit area. Keep autoplay short or provide a pause control. Verify reversal, Escape, touch and the system motion preference.

For [animated SVGs](../assets/INDEX.md), inline the art and scope its reset to the SVG. Give long-running effects a visible stop control. This switch also replaces the [SMIL blob](../assets/liquid-morph-blob/ASSET.md) with its static path.

```html
<label><input id="still" type="checkbox"> Stop decorative motion</label>
<div class="art" aria-hidden="true"><!-- Inline the selected SVG here. --></div>
<style>
  body:has(#still:checked) .art svg * { animation: none !important; }
  body:has(#still:checked) .art .ff5 .morph { display: none; }
  body:has(#still:checked) .art .ff5 .still { display: inline; }
</style>
```

Try [scroll effects](../laboratory/scroll-reveal/RECIPE.md) and [animated wallpaper](../laboratory/line-field/RECIPE.md).

[Emil Kowalski](https://emilkowal.ski/) · [Josh W. Comeau](https://www.joshwcomeau.com/animation/css-transitions/) · [Motion Primitives](https://motion-primitives.com/) · [Scroll-driven Animations](https://www.w3.org/TR/scroll-animations-1/)
