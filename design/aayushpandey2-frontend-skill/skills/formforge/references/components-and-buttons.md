# Components and buttons

Use a button for a command and a link for navigation. Keep one primary action per decision. Match density to the task and retain visible names, pending outcomes and recovery.

```html
<button type="button" class="button swiss">Read notes</button>
<button type="button" class="button industrial">Arm input</button>
<button type="button" class="button brutalist">Join the rally</button>
<button type="button" class="button obsidian">Run query</button>
<button type="button" class="button glass">Show layers</button>
<button type="button" class="button kinetic">Shuffle cards</button>
```

```css
.button {
  box-sizing: border-box; min-block-size: 44px; padding: .55em 1.2em;
  border: 1px solid currentColor; font: 600 1rem/1.2 system-ui;
  cursor: pointer;
}
.button:focus-visible { outline: 3px solid #1458CB; outline-offset: 4px; }
.button:disabled { cursor: default; opacity: .6; }
.swiss { background: #F9F9F4; color: #171717; border-radius: 0; }
.industrial {
  background: linear-gradient(#E9EDF0, #A9B3BB); color: #172128;
  border-color: #54616A; border-radius: .28rem;
  box-shadow: inset 0 1px #FFFFFF, inset 0 -2px #63717C;
}
.industrial:active { box-shadow: inset 0 2px 3px #54616A; }
.brutalist { background: #F2FC48; color: #171717; border-width: 2px; box-shadow: 4px 4px #171717; }
.brutalist:active { box-shadow: 1px 1px #171717; }
.obsidian {
  color: #F5F8FE; border-color: transparent; border-radius: .4rem;
  background: linear-gradient(#151922, #151922) padding-box,
    radial-gradient(ellipse at top, #A6D4FF, #68788B 80%) border-box;
}
.glass { color: #182437; background: #F2F7FF; border-color: #65728A; border-radius: 99rem; }
@supports (backdrop-filter: blur(8px)) {
  .glass { background: #F2F7FFD9; backdrop-filter: blur(8px); }
}
.kinetic { background: #FFD1EE; color: #3F2041; border-radius: 99rem; }
@media (prefers-reduced-motion: no-preference) {
  .kinetic { transition: transform 360ms linear(0, .53 20%, 1.09 51%, .98 76%, 1); }
  .kinetic:enabled:hover { transform: translateY(-2px) scale(1.04); }
  .kinetic:enabled:active { transform: scale(.96); }
}
@media (forced-colors: active) {
  .button { border-color: ButtonText; box-shadow: none; }
  .button:focus-visible { outline-color: Highlight; }
}
```

## Unstyled primitives

Use native disclosure and popover semantics where they fit. For custom composites keep one state owner, derive selected state, and preserve the primitive's keyboard and focus contract. Pass state and behavior as props to visual variants. Handle async cancellation or stale responses at the data boundary.

```html
<details>
  <summary>Query options</summary>
  <label><input type="checkbox" name="archived"> Include archived</label>
</details>
<button type="button" popovertarget="shortcut-help">Keyboard shortcuts</button>
<div id="shortcut-help" popover><kbd>Esc</kbd> closes this hint.</div>
```

Try [action states](../laboratory/mode-instruments/RECIPE.md), [navigation and overlays](../laboratory/spotlight-bento/RECIPE.md), [form elements](../laboratory/operational-queue/RECIPE.md), and [data display](../laboratory/operational-queue/RECIPE.md).

[Base UI](https://base-ui.com/) · [Radix Primitives](https://www.radix-ui.com/primitives) · [shadcn/ui](https://ui.shadcn.com/) · [Origin UI](https://originui.com/) · [Uiverse](https://uiverse.io/) · [Magic UI](https://magicui.design/)
