---
parent-skill: refactoring
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/audit/refactoring/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Audit — Refactoring Smells

## Recipe: Emit Report

1. Build one finding per confirmed smell with `id` (`AUD-REFACTOR-{nnn}`), `title`,
`evidence`, `domain`, `severity`, `impact`, `effort`, `confidence`, `remediation`, and `tags`.
   - Verify: Every finding has all required fields populated and a path:line in evidence.
2. Compute `roi_score = (impact * severity * confidence) / effort` for each finding and sort
the report descending so the highest-leverage refactors appear first.
   - Verify: The report is ordered by roi_score descending with the score shown on each finding.
3. For each finding, write remediation that names the concrete fix and links to the
implementation or strategy skill that performs it, then hand the ranked report off as
the input to scoped fix tasks.
   - Verify: Each remediation names a next step; hot-path items reference test-first strategy skills.

## Recipe: Scan Codebase

1. Run structural tooling — a copy-paste detector (phpcpd), PHPStan or Psalm for dead code
and complexity, and a class-size or churn report — to enumerate candidate smells.
   - Verify: You have a raw list of candidate locations for duplication, dead code, and oversized classes.
2. Open each candidate file, read the code, and confirm the smell is real — count
responsibilities, trace the dependency cycle, or check callers — recording the exact
path:line for evidence.
   - Verify: Every retained candidate has a confirmed path:line and a one-line description of the smell.
3. For each confirmed smell, walk the Decision Engine to set severity and impact by hot-path
and test-coverage status, estimate effort, and assign confidence.
   - Verify: Each candidate has severity, impact, effort (1-5) and confidence (0.5-1.0) grounded in its evidence.
