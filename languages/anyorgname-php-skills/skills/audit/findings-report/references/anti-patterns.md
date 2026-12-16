---
parent-skill: findings-report
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/audit/findings-report/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Audit — Findings Report

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Burying the headline below the detail | Decision-makers scan the top of a document; if the headline is not there they stop reading. | Open with a one-screen summary (totals, band counts, top item), then the Top 20 table, then the cuts. |
| Listing problems with no fixes | A problems-only report creates anxiety and work without telling anyone what to do about it. | Attach a concrete remediation or an explicit next step to every finding, linking a matching skill where one exists. |
| Delivering a wall of prose instead of tables | Prose hides the ranking, buries evidence, and makes it impossible to sort or filter by ROI or effort. | Render the Top 20 as a table with one finding per row and the full schema columns, prose only in the summary. |
