---
id: FF-SRC-0085
schema_version: 1
kind: source
title: Google Fonts CSS2 API
summary: "Request axis ranges explicitly and keep local fallbacks for every role."
url: https://developers.google.com/fonts/docs/css2
redistribution: REFERENCE_ONLY
---

# Google Fonts CSS2 API

```css
@import url("https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,200..800&display=swap");
:root {
  --editorial-display: "Bricolage Grotesque", system-ui, sans-serif;
  --editorial-ink: #272137;
}
h1 { color: var(--editorial-ink); font: 650 3rem/1 var(--editorial-display); font-optical-sizing: auto; }
```

[Original resource](https://developers.google.com/fonts/docs/css2)
