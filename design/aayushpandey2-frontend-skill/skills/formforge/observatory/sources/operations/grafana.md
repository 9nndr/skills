---
id: FF-SRC-0006
schema_version: 1
kind: source
title: Grafana rule and instance state
summary: The documentation distinguishes evaluation outcomes at rule level from state per alert instance.
category: documentation
status: active
url: https://grafana.com/docs/grafana/latest/alerting/monitor-status/view-alert-state/
creator: Grafana Labs
purposes:
- OPERATE
- INFORM
ambition:
- PRESERVE
- RESTRAINED
topics:
- incident-triage
- state-model
- aggregation
accessed_on: '2026-12-03'
license: Research text only. Product UI and distribution rights for captured media were not established.
redistribution: REFERENCE_ONLY
---

# Grafana rule and instance state

## Formforge example

```html
<p id="queue-count" role="status"></p>
<ul id="queue"></ul>
<script>
const rows = [{ id: 'I-12', title: 'Verify receipt', state: 'open' },
  { id: 'I-13', title: 'File receipt', state: 'done' }];
const open = rows.filter(row => row.state === 'open');
document.querySelector('#queue-count').textContent = open.length + ' open';
document.querySelector('#queue').replaceChildren(...open.map(row => {
  const item = document.createElement('li'); item.dataset.id = row.id;
  item.textContent = row.title; return item;
}));
</script>
```

[Original resource](https://grafana.com/docs/grafana/latest/alerting/monitor-status/view-alert-state/) · [FF-TECH-0021](../../../atlas/components/query-owned-queue.md)
