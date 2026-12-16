---
parent-skill: psr12-coding-style
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/psr/psr12-coding-style/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: PSR-12 Coding Style

## Bundling a mass reformat with logic changes

Applying PSR-12 across the whole repo in the same commit as a feature makes the real change impossible to review.

**Why:** The reformat touches thousands of lines, so the meaningful diff is drowned and `git
blame` history for every line is destroyed.

**Fix:** Land the repo-wide reformat as a single isolated commit, then record it in `.git-blame-ignore-revs`.

## Treating the line-length guidance as a hard error

PSR-12 sets a soft 120-character line limit and only recommends staying near 80, not a hard failure at 121.

**Why:** Configuring the checker to hard-fail at 80 characters produces churn and awkward line
breaks that PSR-12 never intended.

**Fix:** Keep the checker's soft limit at 120 and treat 80 as a target, breaking long lines only where it aids readability.

## Mixing tabs and spaces for indentation

An editor configured for tabs while PSR-12 requires four spaces produces files that fail the checker on every line.

**Why:** The mixed indentation is invisible in most diffs but flags hundreds of violations,
burying real review feedback in noise.

**Fix:** Set the editor and an `.editorconfig` to four spaces, then run the auto-fixer once to normalize existing files.
