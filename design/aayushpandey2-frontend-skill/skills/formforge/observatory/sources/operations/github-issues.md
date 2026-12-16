---
id: FF-SRC-0004
schema_version: 1
kind: source
title: GitHub’s public Node.js issue queue
summary: The public queue shows a query field with state tokens, then Open, Active and Closed counts within the list controls.
category: website
status: active
url: https://github.com/nodejs/node/issues
creator: GitHub, with issues from the Node.js project
purposes:
- OPERATE
- EXPLORE
ambition:
- PRESERVE
- RESTRAINED
topics:
- triage
- filtering
- queue-design
accessed_on: '2026-12-03'
license: Project data, GitHub interface and repository code have separate rights. No UI media or code reused.
redistribution: REFERENCE_ONLY
---

# GitHub’s public Node.js issue queue

## Formforge example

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

[Original resource](https://github.com/nodejs/node/issues) · [FF-TECH-0080](../../../atlas/product/raw-changelog-issue-ledger.md)
