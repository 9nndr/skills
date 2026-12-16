---
id: FF-TECH-0083
schema_version: 1
kind: technique
title: "Keyboard-native CLI inspector"
summary: "A real searchable terminal transcript keeps filtering, shortcuts and copying accessible through native controls."
category: product
entry_type: pattern
taste_theme: "T08 Retro Terminal"
status: active
compatibility: "Native HTML and CSS with optional local JavaScript."
select_when:
- "Operators need to search and quote output rapidly."
- "A shortcut vocabulary supplements familiar controls."
avoid_when:
- "Global key bindings would interfere with typing and screen-reader shortcuts."
- "Output must be rendered as unsanitized HTML."
parameters:
- 'Fixed: The transcript is real selectable text and shortcuts are optional.'
- 'Variable: Use a phosphor accent, a fixed monospace output measure and short shortcut badges.'
- 'Fallback: Use an ordinary filter, wrap toggle and copy control without shortcuts.'
responsive: "390px: stack controls before bounded wrapped output. 1440px: pin the filter rail and place selected details beside the readout."
purposes: [OPERATE, EXPLORE]
ambition: [RESTRAINED]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SURFACE]
technical_complexity: moderate
visual_complexity: moderate
source_url: https://github.com/nodejs/node/issues
relations:
  INSPIRED_BY:
  - FF-SRC-0004
---

# Keyboard-native CLI inspector

## Mechanism

```html
<form action="/logs" role="search">
  <label>Filter log <input type="search" name="q"></label><button>Search log</button>
</form>
<pre id="log" tabindex="0" aria-label="Build log"><code>09:10 INFO Cache restored
09:11 WARN Artifact skipped
09:12 INFO Build complete</code></pre>
<style>
#log { overflow: auto; padding: 1rem; background: #142123; color: #DFF5EA; font-variant-numeric: tabular-nums; }
</style>
```

## Verify

Keep transcript text selectable and visibly label search.

## Sources

[FF-SRC-0004](../../observatory/sources/operations/github-issues.md)
