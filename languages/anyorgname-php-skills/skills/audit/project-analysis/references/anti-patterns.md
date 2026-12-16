---
parent-skill: project-analysis
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/audit/project-analysis/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Audit — Project Analysis

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Naming problems with no fix path | A problem statement with no fix path leaves the reader stuck and the finding never gets actioned. | Give every finding a `remediation` field that names the change and links the<br>implementation skill that performs it. |
| Dumping an unranked wall of findings | An unranked dump forces the team to re-prioritise everything by hand, defeating the point of the audit. | Compute `roi_score` for each finding and present them sorted descending, with the<br>top few called out as quick wins. |
| Auditing from assumptions instead of the repo | Assumption-driven findings are frequently wrong for the project at hand and destroy the report's credibility. | Grep and read representative files first, then report only what the code actually<br>shows, citing the sampled paths. |
