---
parent-skill: strategy-test-driven
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-test-driven/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Strategy — Test-Driven Changes

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Rewriting the assertion to match wrong output | Snapshotting the buggy output cements the bug as the specification, defeating the<br>purpose of the test. | Keep the assertion on the correct expected behavior and fix the implementation to<br>produce it. |
| Deleting or skipping a failing test | Silencing a failing test hides a real regression and removes the guard that was<br>protecting the behavior. | Fix the code so the test passes, or if the test's expectation is genuinely wrong,<br>change the expectation deliberately and explain why. |
| Implementing first and deferring the test indefinitely | Untested behavior drifts and regresses silently, and the deferred test rarely<br>gets written once the change is merged. | Write the test as part of the same change, ideally before the implementation, so<br>the behavior ships with its guard. |
