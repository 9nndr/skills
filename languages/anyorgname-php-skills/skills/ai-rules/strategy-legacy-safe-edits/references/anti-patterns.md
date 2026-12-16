---
parent-skill: strategy-legacy-safe-edits
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-legacy-safe-edits/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Strategy — Legacy-Safe Edits

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Modernizing legacy code during an unrelated fix | It couples a risky modernization with a small fix, expanding the blast radius on<br>untested code. | Make the minimal fix in the legacy style; propose modernization as a separate,<br>planned effort. |
| Reformatting a whole legacy file | The reformatting buries the real change, destroys blame, and can shift behavior<br>in whitespace-sensitive legacy code. | Match the file's existing formatting and touch only the lines the task needs. |
| Replacing a working legacy API call | Legacy APIs often carry subtle behavior the modern call does not reproduce,<br>causing hard-to-trace regressions. | Keep the existing legacy API call and change only what the task requires. |
