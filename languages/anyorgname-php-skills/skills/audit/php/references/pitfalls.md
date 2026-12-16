---
parent-skill: php
purpose: pitfalls
layer: 2
load-when: Agent hits a subtle bug or unexpected behavior
---
<!-- generated: do not edit — source: knowledge/atoms/audit/php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Pitfalls: PHP Codebase Audit

## Grep matches inside comments and strings

A naive grep for `each(` or `mysql_` matches occurrences inside comments, docblocks,
and string literals, inflating the finding count with false positives.

**Why:** Reporting non-executable matches as findings wastes reviewer time and lowers confidence in the whole audit.

**Fix:** Corroborate grep hits by opening the file, and prefer an AST-aware tool (PHPStan,
Rector `--dry-run`) that ignores comments and strings; lower `confidence` when
unverified.

## Recommending a blind strict_types sweep

Advising a mass `declare(strict_types=1)` insertion across untested files can break
runtime type coercion (for example numeric strings passed to typed parameters).

**Why:** strict_types changes coercion behavior, so a blind sweep introduces regressions the audit was meant to prevent.

**Fix:** Rate strict_types findings with a realistic `effort` that accounts for test
coverage, and recommend enabling it file-by-file behind tests, not repo-wide.

## Scanning vendor and generated code

Including `vendor/`, build output, and generated files in the scan floods the report
with findings the team cannot fix and does not own.

**Why:** Third-party debt is not actionable for this repo and drowns the findings that are.

**Fix:** Exclude `vendor/`, `node_modules/`, caches, and generated directories from the scan
and state the scoped paths in the report.
