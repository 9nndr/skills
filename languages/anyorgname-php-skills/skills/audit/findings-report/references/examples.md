---
parent-skill: findings-report
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/audit/findings-report/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: The three-section audit deliverable

_A ranked findings list must become the deliverable — a summary header, a Top 20 by
ROI table with the full schema, and the Quick wins and Strategic cuts, each row
carrying evidence and remediation. The good path renders all three; the wrong path
ships prose with no evidence._

## GOOD

```text version=8.2
# Audit summary
14 findings · P0:2 P1:5 P2:4 P3:3 · top item AUD-SEC-002 (roi 5.9)

## Top 20 by ROI
| id          | domain | sev | imp | eff | conf | roi | evidence            | remediation                       |
|-------------|--------|-----|-----|-----|------|-----|---------------------|-----------------------------------|
| AUD-SEC-002 | sec    | 5   | 5   | 4   | 0.95 | 5.9 | Search.php:88       | security/sql-injection-prevention |
| AUD-DB-014  | db     | 3   | 4   | 2   | 0.90 | 5.4 | ReportRepo.php:41   | laravel/eloquent-relationships    |

## Quick wins (effort <= 2)
| AUD-DB-014 | db | roi 5.4 | ReportRepo.php:41 | add eager loading |

## Strategic (effort >= 4)
| AUD-SEC-002 | sec | roi 5.9 | Search.php:88 | parameterize all query builders |
```

## Edge Cases

### A finding with no known fix

_When: The evidence is solid but no remediation is known yet_

```text version=8.2
| AUD-PERF-009 | perf | 3 | 3 | 3 | 0.7 | 2.1 | Cache.php:120 | investigate: profile before fixing |
# remediation cell is a next step, never blank
```

## BAD

```text version=8.2
Findings: the search page is vulnerable and the report page is slow.
We should probably fix the SQL and add some caching at some point.
# prose, no ids, no evidence lines, no ROI, nothing sortable or actionable
```

## WHY

The good deliverable leads with a summary, renders the Top 20 as a schema-complete
ROI-sorted table, derives the effort cuts from the same ranking, and gives every row
an evidence path and a remediation link. The wrong version is prose with no ids, no
evidence, no ROI, and no fixes — unsortable, unverifiable, and unactionable.
