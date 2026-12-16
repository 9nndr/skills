---
id: FF-SRC-0055
schema_version: 1
kind: source
title: Every Layout’s Sidebar
summary: The Sidebar wraps when the main column can no longer maintain its minimum share.
category: documentation
status: active
url: https://every-layout.dev/layouts/sidebar/
creator: Heydon Pickering and Andy Bell
purposes:
- INFORM
- LEARN
ambition:
- RESTRAINED
- EXPRESSIVE
topics:
- intrinsic sizing
- wrapping
accessed_on: '2026-12-11'
redistribution: REFERENCE_ONLY
---

# Every Layout’s Sidebar

## Formforge example

```css
.sidebar {
  display: flex; flex-wrap: wrap; gap: 1rem;
}
.sidebar > aside { flex: 1 1 16rem; }
.sidebar > main { flex: 999 1 0; min-inline-size: min(100%, 52ch); }
```

[Original resource](https://every-layout.dev/layouts/sidebar/)
