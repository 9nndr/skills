---
id: FF-SRC-0089
schema_version: 1
kind: source
title: "SVG Spinners"
summary: "Compare CSS and SMIL versions of 46 spinners on a 24 × 24 grid."
category: motion-space
status: active
url: https://github.com/n3r4zzurr0/svg-spinners
redistribution: REFERENCE_ONLY
---

# SVG Spinners

MIT. The project lists the CSS pulse at 301 bytes and the CSS quarter ring at 428 bytes. Larger designs vary.

## Formforge example

```html
<svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true">
  <style>
    @media (prefers-reduced-motion: no-preference) {
      .ff-wait { transform-origin: 12px 12px; animation: ff-spin 1s linear infinite; }
      @keyframes ff-spin { to { transform: rotate(360deg); } }
    }
  </style>
  <circle class="ff-wait" cx="12" cy="12" r="9" fill="none"
    stroke="currentColor" stroke-width="2" stroke-dasharray="15 42"/>
</svg>
<span role="status">Saving…</span>
```

[Original resource](https://github.com/n3r4zzurr0/svg-spinners)
