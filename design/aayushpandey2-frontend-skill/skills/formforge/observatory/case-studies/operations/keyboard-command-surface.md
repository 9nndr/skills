---
id: FF-STUDY-0035
schema_version: 1
kind: study
title: Keyboard-first command palette and restrained density
summary: Use contextual command scope, a visible selection and an explicit recovery path.
category: operational
status: active
purposes:
- OPERATE
- EXPLORE
ambition:
- RESTRAINED
source_url: https://vercel.com/design/guidelines
relations:
  INSPIRED_BY:
  - FF-SRC-0056
  - FF-SRC-0060
  COMPLEMENTS:
  - FF-TECH-0046
---

# Keyboard-first command palette and restrained density

GitHub’s documentation describes contextual suggestions, keyboard execution and an Escape dismissal.

## Transfer

Keep a visible command trigger and native search even when no global shortcut is assigned.

```html
<button type="button" popovertarget="command-lookup">Find action</button>
<div id="command-lookup" popover>
  <form action="/actions" role="search"><label>Action name <input type="search" name="q"></label><button>Search</button></form>
  <ul><li><a href="/actions/import">Import log</a></li></ul>
</div>
```

Signed-in behavior, reference contrast and assistive output were outside scope.

[FF-SRC-0056](../../sources/operations/vercel-web-interface-guidelines.md) · [FF-SRC-0060](../../sources/operations/laws-of-ux.md) · [FF-TECH-0046](../../../atlas/components/command-palette-ascii-menu.md)
