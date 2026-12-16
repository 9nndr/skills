---
parent-skill: bitrix
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/audit/bitrix/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Audit — Bitrix Smells

## Recipe: Emit Report

1. Build one finding per confirmed smell with `id` (`AUD-BITRIX-{nnn}`), `title`, `evidence`,
`domain`, `severity`, `impact`, `effort`, `confidence`, `remediation`, and `tags`; mark legacy
findings with legacy-safe remediation.
   - Verify: Every finding has all required fields populated and a path:line in evidence.
2. Compute `roi_score = (impact * severity * confidence) / effort` for each finding and sort the
report descending so cheap high-impact fixes (agent-to-cron, add cache) lead over expensive
legacy migrations.
   - Verify: The report is ordered by roi_score descending with the score shown on each finding.
3. For each finding, write remediation that names the fix and links to the Bitrix implementation
skill that performs it (kernel-main-module for D7 and agents, cache-layers for managed cache),
then hand the ranked report off as input to scoped, legacy-safe fix tasks.
   - Verify: Each remediation names a next step; legacy items reference the safe-edits strategy and the kernel skill.

## Recipe: Scan Bitrix

1. Grep for legacy markers (`CModule::IncludeModule`, `$APPLICATION`, `CIBlock`) beside D7
(`\Bitrix\Main`, `Loader`), inspect large component.php/template files, list the agents table,
and find cache calls and cross-module references.
   - Verify: You have candidate locations for legacy/D7 mixing, cache misuse, component god-objects, agents, and boundary leaks.
2. Open each candidate and confirm the smell — read component.php, check whether an agent runs
from cron or page hits, verify the cache key covers its inputs and has tags, and trace the
cross-module reference — recording the exact path:line.
   - Verify: Every retained candidate has a confirmed path:line and, for agents, its hit-vs-cron status.
3. Walk the Decision Engine to classify each confirmed smell as legacy-safe, reliability, or
boundary, set severity and impact from that class, estimate effort honestly (legacy migrations
are expensive), and assign confidence.
   - Verify: Each candidate has severity, impact, effort (1-5) and confidence (0.5-1.0) grounded in its evidence.
