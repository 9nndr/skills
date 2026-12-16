---
parent-skill: performance
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/audit/performance/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Performance Audit

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Caching over a broken query instead of fixing it | Caching a pathological query hides the defect, adds invalidation complexity, and still pays the cost on cache miss. | Fix the root cause first (eager-load, add the index), then cache the already-fast<br>result only if the request frequency justifies it. |
| Reporting slowness with no call site or metric | An unlocated, unmeasured slowness claim cannot be verified, ranked, or fixed. | Attach `evidence: path/File.php:line` plus a metric (query count, timing, EXPLAIN) to<br>every AUD-PERF finding. |
| Prioritising micro-optimizations over hot paths | Micro-tweaks have negligible impact and distract from the few findings that actually move the needle. | Rank by ROI so measured, high-impact bottlenecks lead and speculative micro-optimizations<br>sink or are dropped. |
