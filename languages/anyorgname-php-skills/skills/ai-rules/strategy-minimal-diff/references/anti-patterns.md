---
parent-skill: strategy-minimal-diff
purpose: anti-patterns
layer: 1
load-when: Agent needs to avoid known bad patterns
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-minimal-diff/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Anti-patterns: Strategy — Minimal Diff Edits

| Anti-pattern | Why it fails | Do instead |
| --- | --- | --- |
| Bundling a refactor into a bug fix | Mixing concerns makes the diff impossible to review cleanly and impossible to<br>revert without losing the fix. | Land the minimal fix first; propose the refactor as a distinct, separate change. |
| Rewriting a file to change one line | A full replacement forces a full re-review and risks reverting unrelated code<br>that already worked. | Apply a targeted edit to the specific lines and leave the rest byte-for-byte<br>unchanged. |
| Restyling untouched code to your preference | Style-only edits add noise, break blame, and can conflict with the project's<br>agreed conventions. | Follow the file's existing conventions and touch only the lines the request<br>requires. |
