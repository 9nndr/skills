# Accessibility engineering

Prefer native semantics. Verify names, focus order, 200% text zoom, contrast, forced colors and reduced motion. Render live regions before updating them. Update status once per settled action.

```html
<div role="toolbar" aria-label="Document actions" id="actions">
  <button type="button" tabindex="0">Bold</button>
  <button type="button" tabindex="-1">Italic</button>
  <button type="button" tabindex="-1">Underline</button>
</div>
<p id="status" role="status" aria-live="polite"></p>
<script>
  const toolbar = document.querySelector('#actions');
  const buttons = [...toolbar.querySelectorAll('button')];
  toolbar.addEventListener('keydown', event => {
    const index = buttons.indexOf(event.target);
    if (index < 0) return;
    const direction = getComputedStyle(toolbar).direction === 'rtl' ? -1 : 1;
    const last = buttons.length - 1;
    const next = { ArrowLeft: (index - direction + buttons.length) % buttons.length,
      ArrowRight: (index + direction + buttons.length) % buttons.length, Home: 0, End: last }[event.key];
    if (next === undefined) return;
    event.preventDefault();
    event.target.tabIndex = -1;
    buttons[next].tabIndex = 0;
    buttons[next].focus();
  });
  toolbar.addEventListener('focusin', event => {
    if (buttons.includes(event.target)) buttons.forEach(button => {
      button.tabIndex = button === event.target ? 0 : -1;
    });
  });
</script>
```

```css
:focus-visible { outline: 3px solid #1551BD; outline-offset: 3px; }
[id] { scroll-margin-block-start: var(--sticky-offset, 1rem); }
@media (forced-colors: active) {
  :focus-visible { outline-color: Highlight; }
  [aria-pressed="true"] { border: 2px solid ButtonText; text-decoration: underline; }
}
```

Use a visible label and text error per invalid input. For dialogs, choose initial focus, support Escape and return focus on close. In menus or toolbars with disabled items, define whether disabled items remain focusable according to the chosen pattern.

[WAI-ARIA Authoring Practices](https://www.w3.org/WAI/ARIA/apg/) · [WCAG 2.2](https://www.w3.org/TR/WCAG22/)
