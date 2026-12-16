---
parent-skill: roi-prioritization
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/audit/roi-prioritization/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Audit — ROI Prioritization

## Recipe: Assign Bands

1. Walk the sorted list top-down and assign P0/P1/P2/P3 by ROI, then apply the security
override so any severity-5 security finding is promoted to P0.
   - Verify: Every finding has a band and no severity-5 security finding sits below P0.
2. Emit the roi-ranked artifact — findings in ROI order, each showing its four inputs,
computed score, band, and evidence pointer — as the input the report stage consumes.
   - Verify: The output is ROI-ordered, each row shows its math and band, and it hands off cleanly.

## Recipe: Score Findings

1. For every finding assign impact (1-5), severity (1-5), effort (1-5, floor 1), and
confidence (0.5-1.0), anchoring each to concrete evidence rather than a hunch.
   - Verify: Each finding has four in-range inputs and each cites what justifies it.
2. Compute roi = (impact * severity * confidence) / effort, round to one decimal, and
sort descending, breaking ties by severity, impact, lower effort, confidence, id.
   - Verify: The list is sorted by ROI and re-running it yields the identical order.
