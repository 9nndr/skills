---
parent-skill: findings-report
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/audit/findings-report/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Audit — Findings Report

## Recipe: Effort Cuts

1. From the same ranked list, derive the Quick wins list (effort <= 2) and the
Strategic backlog (effort >= 4), cross-listing findings that qualify for both a cut
and the Top 20.
   - Verify: Quick wins holds only effort-2-or-less rows and Strategic holds only effort-4-or-more rows.
2. Give every row a remediation, linking a matching skill where one exists and an
explicit next step where none does, then emit the report as the audit.report artifact.
   - Verify: No row has an empty remediation cell and the finished report is emitted.

## Recipe: Render Report

1. Drop any finding lacking an evidence pointer, then write the summary header — total
findings, counts per P0-P3 band, and the single highest-ROI item.
   - Verify: Only evidence-backed findings remain and the report opens with a one-screen summary.
2. Render the Top 20 by ROI as a table with the full schema columns (id, title, domain,
severity, impact, effort, confidence, roi_score, evidence, remediation) in ranked
order.
   - Verify: The Top 20 table is ROI-sorted with one finding per row and no empty cells.
