---
parent-skill: performance
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/audit/performance/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Performance Audit

## Recipe: Quick Wins

1. Separate the config-only, near-zero-risk wins (enable opcache, add a missing index)
into a quick-wins section so they can ship ahead of code changes.
   - Verify: The report has a quick-wins section listing high-ROID config and index findings.
2. For the code-level findings (N+1, caching), link databases/redis or the ORM
eager-loading skill as remediation and note the invalidation or test preconditions
each needs.
   - Verify: Each code-level finding links a fix skill and states its preconditions.

## Recipe: Scan Perf

1. Identify the highest-traffic endpoints and capture a baseline — query count and log,
EXPLAIN on slow queries, a profiler timing, and the opcache status — before judging
anything.
   - Verify: You have measured query counts, EXPLAIN plans, and opcache status for the hot paths.
2. Route each measured bottleneck through the decision engine — N+1, missing index,
uncached hot path, or opcache/config — and confirm the root cause rather than a
symptom.
   - Verify: Each bottleneck is classified and its root cause is confirmed with a metric.
3. Write each bottleneck as an AUD-PERF finding with path:line and its metric, compute
roi_score, sort descending, and cross-link the caching or query fix skill.
   - Verify: Findings are sorted by roi_score, each with a metric, evidence, and a remediation link.
