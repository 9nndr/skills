---
parent-skill: roi-prioritization
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/audit/roi-prioritization/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Audit — ROI Prioritization

## Notes

- **Scoring model is language-version independent** — The ROI model itself is independent of the PHP version, but the severity you assign
a finding often is not — a deprecation is severity-2 on PHP 7.4 yet severity-4 once
the project moves to 8.x, so rescore severity against the resolved runtime.
