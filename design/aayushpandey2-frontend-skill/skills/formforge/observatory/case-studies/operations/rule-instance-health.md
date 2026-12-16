---
id: FF-STUDY-0005
schema_version: 1
kind: study
title: Grafana alert rule health and instance drill-down
summary: Treat rule roll-up, evaluation health and per-instance alert state as separate questions connected by drill-down.
category: operational
status: active
purposes:
- OPERATE
- INFORM
ambition:
- RESTRAINED
source_url: https://grafana.com/docs/grafana/latest/alerting/monitor-status/view-alert-state/
relations:
  INSPIRED_BY:
  - FF-SRC-0006
  COMPLEMENTS:
  - FF-TECH-0021
---

# Grafana alert rule health and instance drill-down

Grafana describes rule roll-up and rule health separately from per-instance state.

## Transfer

Keep evaluation health and alert instances visibly decoupled.

```html
<article>
  <h2>Inlet pressure rule</h2>
  <dl><dt>Rule health</dt><dd>Evaluation delayed</dd><dt>Alert instances</dt><dd>2 firing</dd></dl>
  <a href="/rules/inlet/instances?state=firing">View two firing instances</a>
</article>
```

Grafana Labs monitoring documentation. Application navigation and configuration-specific timing unverified.

[FF-SRC-0006](../../sources/operations/grafana.md) · [FF-TECH-0021](../../../atlas/components/query-owned-queue.md)
