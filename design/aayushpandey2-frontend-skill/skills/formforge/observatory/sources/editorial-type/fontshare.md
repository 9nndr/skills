---
id: FF-SRC-0078
schema_version: 1
kind: source
title: Fontshare
summary: Typeface catalog and stylesheet API. Verify the license for each family.
category: documentation
status: active
url: https://www.fontshare.com/
creator: Indian Type Foundry
redistribution: REFERENCE_ONLY
---

# Fontshare

## Formforge example

```css
@import url("https://api.fontshare.com/v2/css?f%5B%5D=general-sans@400,600&display=swap");
:root {
  --font-interface: "General Sans", system-ui, sans-serif;
}
body { font: 400 1rem/1.5 var(--font-interface); }
h1 { font-weight: 600; }
```

[Original resource](https://www.fontshare.com/)
