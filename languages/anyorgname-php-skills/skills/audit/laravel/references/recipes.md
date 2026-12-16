---
parent-skill: laravel
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/audit/laravel/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: Audit — Laravel Smells

## Recipe: Emit Report

1. Build one finding per confirmed smell with `id` (`AUD-LARAVEL-{nnn}`), `title`, `evidence`,
`domain`, `severity`, `impact`, `effort`, `confidence`, `remediation`, and `tags`, redacting
any secret values.
   - Verify: Every finding has all required fields populated, a path:line in evidence, and no live secrets echoed.
2. Compute `roi_score = (impact * severity * confidence) / effort` for each finding and sort
the report descending so leaked secrets and hot-path N+1 lead.
   - Verify: The report is ordered by roi_score descending with the score shown on each finding.
3. For each finding, write remediation that names the fix and links to the Laravel
implementation skill that performs it (queues, eloquent-relationships,
service-container), then hand the ranked report off as input to scoped fix tasks.
   - Verify: Each remediation names a next step; queue and N+1 items reference the matching implementation skill.

## Recipe: Scan Laravel

1. Grep controllers for `$request->all()` / inline validation, domain classes for facade
calls, config and .env for `QUEUE_CONNECTION` and committed secrets, and Eloquent loops
for per-row relation access.
   - Verify: You have candidate locations for missing FormRequests, facade abuse, sync queues, secrets, and N+1.
2. Open each candidate and confirm the smell — read the controller, check the production
config value, verify the secret is real (not a placeholder), and measure the N+1 with the
query log — recording the exact path:line.
   - Verify: Every retained candidate has a confirmed path:line and, for N+1, a measured query count.
3. Walk the Decision Engine to classify each confirmed smell as security, reliability, or
maintainability, then set severity and impact from that class and estimate effort and
confidence.
   - Verify: Each candidate has severity, impact, effort (1-5) and confidence (0.5-1.0) grounded in its evidence.
