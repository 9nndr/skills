---
parent-skill: findings-report
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/audit/findings-report/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Audit — Findings Report

## Rendering findings without their evidence path

Trimming the evidence column to make the table fit, leaving rows that assert a
problem with no line the reader can jump to.

**Why:** An evidence-less row is unverifiable and erodes trust in the whole report.

**Fix:** Keep the evidence column non-negotiable; if space is tight, shorten titles or move
detail to an appendix, never remove the path:line pointer.

## Padding the Top 20 with filler findings

Inventing or duplicating low-value findings to fill a Top 20 table when the audit
genuinely found fewer.

**Why:** Filler dilutes the signal and trains readers to distrust the ranking.

**Fix:** Show only real findings; rename the section Top findings by ROI when there are fewer
than 20 and leave it at that.

## Quietly re-ranking findings in the report

Reordering rows in the report by hand — bumping a pet finding up or a politically
awkward one down — so the report no longer matches the computed ranking.

**Why:** A hand-reordered report breaks the reproducible link to the ROI model and reintroduces bias.

**Fix:** Render strictly in the roi-ranked order; if the order looks wrong, fix the scores in
the prioritization step and re-run, do not edit the report.
