---
parent-skill: project-analysis
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/audit/project-analysis/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Audit — Project Analysis

## Recipe: Run Audit

1. Detect the stack from `composer.json`, `php -v`, and framework markers, then grep
and open representative modules for each domain (php, security, performance).
   - Verify: You can name the PHP version, frameworks, and the concrete files you sampled.
2. For each issue, write a finding with `id` AUD-{domain}-{nnn}, a `title`, `evidence`
as `path:line`, `domain`, and 1-5 ratings for `severity`, `impact`, and `effort`
plus a 0.5-1.0 `confidence`.
   - Verify: Every finding has an id, a path:line evidence string, and all rating fields set.
3. Compute `roi_score = (impact * severity * confidence) / effort`, sort findings
descending, and set each `remediation` to the implementation skill that fixes it.
   - Verify: The report is sorted by roi_score and each finding links a remediation skill.
4. Group findings by root cause across domains and merge duplicates — union the
evidence and tags, keep the highest severity and impact — so each real issue appears
exactly once before ranking.
   - Verify: No two findings point at the same root cause and every merged finding keeps its evidence.
5. Hand the merged findings to audit/roi-prioritization to rank and band them, then to
audit/findings-report to render the Top 20 by ROI, quick wins, and strategic backlog
as the findings-ranked deliverable.
   - Verify: The output is an ROI-ranked report with the three sections and a remediation per row.

## Recipe: Navigate Hub

1. Check what already exists — a stack profile, raw findings, merged findings, a ranked
list — and use the phase tree to identify which of recon, scan, merge, rank, or
deliver you are actually in.
   - Verify: You can name the current phase and the artifact it must produce next.
2. Delegate the current phase to its specialist — stack-detection for recon,
roi-prioritization for ranking, findings-report for delivery — then return to the hub
to advance to the next phase.
   - Verify: The right specialist skill ran for the phase and control returned to the hub.
