---
parent-skill: opcache
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/performance/opcache/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: PHP OPcache

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Shipping production with OPcache disabled | Without OPcache each request re-parses and re-compiles all included files, a large avoidable CPU cost. | Enable OPcache with adequate memory in every production and staging image, and<br>assert it is on during a smoke test. |
| Preloading the entire application including volatile code | Over-preloading trades startup memory and deploy friction for classes that rarely run. | Preload the framework core and a curated set of hot, stable classes; leave<br>volatile or rarely-used code to normal autoloading. |
| Calling opcache_reset() from application code per request | A mid-traffic reset triggers a global recompilation storm, spiking latency for all concurrent requests. | Reset only from the deploy pipeline (or via FPM reload) exactly once per release,<br>never from application request code. |
