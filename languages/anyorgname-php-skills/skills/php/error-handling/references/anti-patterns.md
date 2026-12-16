---
parent-skill: error-handling
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/php/error-handling/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: PHP Error Handling

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Catching Throwable everywhere | Blanket catches hide programming errors, defeat fail-fast behavior, and turn every bug into a swallowed no-op. | Catch specific, recoverable exception types locally and let one top-level handler<br>(framework exception handler) deal with the unexpected `\Throwable`. |
| Silencing with the @ operator | The `@` operator suppresses the diagnostic but not the underlying problem, and it<br>disables logging so the failure vanishes. | Fix the condition that triggers the warning, guard with a check, or catch the<br>exception the operation throws; never mask it with `@`. |
| Using exceptions for normal control flow | Exceptions are costly and obscure intent when used for expected branches; they should signal genuinely exceptional states. | Return a nullable value, an Option/Result type, or a boolean for expected outcomes and reserve exceptions for real failures. |
