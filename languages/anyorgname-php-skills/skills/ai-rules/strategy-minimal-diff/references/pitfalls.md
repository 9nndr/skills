---
parent-skill: strategy-minimal-diff
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-minimal-diff/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: Strategy — Minimal Diff Edits

## Editor auto-formats the whole file

A format-on-save or auto-formatter rewrites the whole file, turning a one-line
fix into a hundred-line diff.

**Why:** Reviewers cannot separate the real change from the whitespace churn, and git
blame is destroyed for every reformatted line.

**Fix:** Disable format-on-save for the change, or reformat only the lines you edited, so
the diff reflects only the intended fix.

## Regenerating a file silently drops detail

Rewriting a file from memory instead of editing it drops comments, edge-case
handling, and formatting that were not part of the request.

**Why:** Detail the model does not "remember" simply vanishes, causing subtle regressions
that are hard to trace.

**Fix:** Edit the existing content in place; never regenerate a file you could have
patched.

## Fixing nearby code you were not asked to touch

While making the requested change you "improve" adjacent code that was working
fine, widening the diff and the blast radius.

**Why:** Untested incidental changes can break behavior the request never involved, and
they bury the actual fix.

**Fix:** Change only what the request needs; record adjacent improvements as a separate
follow-up.
