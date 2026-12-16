---
parent-skill: findings-report
purpose: core
layer: 2
load-when: Agent needs the mental model and key abstractions
---
<!-- generated: do not edit — source: knowledge/atoms/audit/findings-report/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Core guidance: Audit — Findings Report

## Show the full finding schema in the Top 20

The Top 20 table shows id, title, domain, severity, impact, effort, confidence,
roi_score, evidence, and remediation, one finding per row, sorted by roi_score
descending, so the ranking and its justification are visible together.

**Why:** A ranked table that hides the scoring inputs cannot be trusted or challenged; the
full schema keeps the deliverable transparent.

## Open with a scannable summary header

Lead the report with a one-screen summary — total findings, counts by P0/P1/P2/P3
band, and the single highest-ROI item — before the tables, so a reader gets the
headline without scrolling.

**Why:** Stakeholders decide whether to read on from the summary; burying the headline under
a 20-row table loses the audience.
