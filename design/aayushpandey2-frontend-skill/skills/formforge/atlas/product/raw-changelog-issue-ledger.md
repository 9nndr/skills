---
id: FF-TECH-0080
schema_version: 1
kind: technique
title: "Raw changelog issue ledger"
summary: "A blunt chronological ledger exposes dates, issue titles and bold status stamps with minimal chrome."
category: product
entry_type: pattern
taste_theme: "T04 Neo-Brutalist"
status: active
compatibility: "Native HTML and CSS or local SVG."
select_when:
- "The workflow is chronological and needs fast scanning."
- "Issue state words are short and distinct."
avoid_when:
- "A timeline would bury active work requiring triage by priority."
- "Status changes need more detail than a simple stamp."
parameters:
- 'Fixed: Dates and issue links remain visible and source-ordered.'
- 'Variable: Use thick ink dividers, one acid state stamp and direct item titles.'
- 'Fallback: Use plain date headings and stamped status words in forced colors.'
responsive: "390px: stack status and date next to each title in compact rows. 1440px: use a fixed date track and align status stamps to the edge."
purposes: [OPERATE, INFORM]
ambition: [EXPRESSIVE]
intents: [CREATE, REDESIGN, REFINE, ADAPT]
scope: [SURFACE]
technical_complexity: simple
visual_complexity: moderate
source_url: https://github.com/nodejs/node/issues
relations:
  INSPIRED_BY:
  - FF-SRC-0004
---

# Raw changelog issue ledger

## Mechanism

```html
<ol class="ledger">
  <li><time datetime="2026-06-09">9 June</time> <a href="/issues/18">#18 Preserve print headers</a> <strong>Released</strong></li>
  <li><time datetime="2026-06-08">8 June</time> <a href="/issues/16">#16 Clarify save errors</a> <strong>In review</strong></li>
</ol>
<style>
.ledger li { display: flex; flex-wrap: wrap; gap: .75rem; border-block-end: 1px solid #3A3833; padding-block: .65rem; }
.ledger strong { border: 2px solid currentColor; padding-inline: .3rem; }
</style>
```

## Verify

Expose time, identifier and named status in each row.

## Sources

[FF-SRC-0004](../../observatory/sources/operations/github-issues.md)
