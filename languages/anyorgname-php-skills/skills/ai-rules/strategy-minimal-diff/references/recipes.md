---
parent-skill: strategy-minimal-diff
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-minimal-diff/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Strategy — Minimal Diff Edits

## Recipe: Minimal Edit

1. Read the relevant code and identify the smallest span of lines that must change
to satisfy the request.
   - Verify: The identified span is limited to what the request needs, with no adjacent code
included.
2. Edit only those lines in place, matching the surrounding style, then read the
resulting diff and remove any incidental change.
   - Verify: The diff contains only the lines required by the request and no reformatting or
unrelated edits.
