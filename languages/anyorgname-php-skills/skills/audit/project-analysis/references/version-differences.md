---
parent-skill: project-analysis
purpose: version-differences
layer: 3
load-when: Agent targets a specific PHP/framework version
---
<!-- generated: do not edit — source: knowledge/atoms/audit/project-analysis/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Version Differences: Audit — Project Analysis

## Notes

- **The audit method spans PHP 7.4 through 8.4** _(PHP >=7.4)_ — The finding schema and ROI ranking are version-agnostic and apply to any PHP 7.4+
codebase; only the domain-specific checks (for example php version drift) tighten
their thresholds against the target's PHP version.
