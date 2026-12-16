---
parent-skill: php
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/audit/php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: PHP Codebase Audit

## Recipe: Assemble Report

1. Assemble the AUD-PHP findings into a report with a header (target version, scope),
a ROI-sorted table, and a called-out quick-wins section for high-ROI, low-effort
items.
   - Verify: The report has a header, a ROI-sorted table, and a quick-wins callout.
2. For the top findings, link php/migrate-php74-to-php80 (or the relevant skill) as the
remediation and note any preconditions such as test coverage the migration needs.
   - Verify: The top findings each name a remediation skill and any stated precondition.

## Recipe: Scan Drift

1. Read composer.json and CI to fix the target PHP version, then set the scan scope to
application source only, excluding vendor and generated directories.
   - Verify: The target version and the scanned paths are recorded in the report header.
2. Grep for removed symbols and missing strict_types, then corroborate hits with
PHPStan or a Rector dry-run, opening each file to reject comment and string matches.
   - Verify: Each candidate hit is confirmed in the file and false positives are dropped.
3. Write each confirmed issue as an AUD-PHP finding with path:line evidence and 1-5
ratings, compute roi_score, sort descending, and cross-link the migration skill.
   - Verify: The report lists AUD-PHP findings sorted by roi_score, each with evidence and a remediation link.
