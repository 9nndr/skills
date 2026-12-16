---
parent-skill: baseline
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/phpstan/baseline/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: PHPStan Baseline

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Baselining everything to claim a high level | A huge baseline at max level means almost no real code is actually analysed at that<br>level; the badge is misleading and new code still slips through. | Raise the level in steps, fixing errors at each step, and keep the baseline small<br>so the reported level reflects real coverage. |
| Gitignoring the baseline file | If the baseline is untracked, CI has nothing to include, so either analysis fails<br>everywhere or each machine regenerates a different baseline and results diverge. | Commit `phpstan-baseline.neon` alongside `phpstan.neon` so every environment<br>freezes the same set of errors. |
| Regenerating the baseline to make CI green | Regenerating absorbs the new error into the baseline, so the very bug analysis<br>caught ships silently and the baseline grows instead of shrinking. | Fix the new error in the PR; reserve baseline regeneration for deliberate,<br>reviewed events like a level bump. |
