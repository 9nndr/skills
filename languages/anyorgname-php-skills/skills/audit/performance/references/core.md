---
parent-skill: performance
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/audit/performance/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Performance Audit

## Flag recomputed hot paths as cache candidates

Identify expensive computations or queries that repeat on every request with stable
inputs (config lookups, catalogue aggregates, rendered fragments) and raise a
caching finding, sizing impact by request frequency times per-call cost.

**Why:** Caching a stable, hot result removes the cost from every request for the price of one computation.
