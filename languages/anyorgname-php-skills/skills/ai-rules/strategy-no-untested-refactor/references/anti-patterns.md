---
parent-skill: strategy-no-untested-refactor
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-no-untested-refactor/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Strategy — No Untested Refactor

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Sneaking a behavior change into a refactor | It muddies the diff and makes it impossible to attribute a changed test to the<br>right edit. | Land the pure refactor first, then make the behavior change as its own tested<br>step. |
| One big-bang refactor with no checkpoints | If the final result differs from the original, there is no way to pinpoint which<br>of the many changes caused it. | Take small behavior-preserving steps and re-run the tests after each one. |
| Refactor first, add tests later | Post-hoc tests lock in the new behavior and can never prove the refactor<br>preserved the old behavior. | Write the characterization tests against the original code before touching it. |
