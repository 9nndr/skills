---
parent-skill: roi-prioritization
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/audit/roi-prioritization/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Audit — ROI Prioritization

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Hiding the scoring inputs behind a single number | Without the inputs, reviewers must trust the ranking blindly and cannot catch an inflated impact or a bad effort guess. | Always print impact, severity, confidence, effort, and the computed score together so the math is reproducible. |
| Leaving tied findings in arbitrary order | A non-deterministic order makes two runs of the same audit disagree, which undermines the deliverable. | Apply the fixed tie-break chain ending on finding id so equal scores always sort the same way. |
| Ranking by severity alone | A severity-only list pushes expensive, low-confidence work ahead of quick, certain fixes with more return. | Rank by the full ROI formula, then use severity only as the first tie-breaker and the P0 security override. |
