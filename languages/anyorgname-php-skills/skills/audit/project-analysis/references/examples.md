---
parent-skill: project-analysis
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/audit/project-analysis/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A structured finding with evidence and ROI

_An audit of a legacy shop found a repository method concatenating request input
into SQL. The auditor records it as a structured finding and ranks it by ROI._

## GOOD

```yaml version=7.4
# A well-formed finding: id, evidence, ratings, ROI, and a cross-linked fix.
- id: AUD-SEC-001
  title: SQL injection in product search
  evidence: src/Repository/ProductRepository.php:88
  domain: security
  severity: 5      # exploitable, data exfiltration
  impact: 5        # affects the public catalogue endpoint
  effort: 2        # swap to a prepared statement
  confidence: 0.9  # payload reproduced locally
  roi_score: 11.25 # (impact 5 * severity 5 * confidence 0.9) / effort 2
  remediation: Parameterize the query per security/sql-injection-prevention.
  tags: [sql, injection, report]
```

## Edge Cases

### A low-ROI finding that should sink to the bottom

_When: The fix is expensive and the impact is small, so it must not jump the queue_

```yaml version=7.4
- id: AUD-PHP-014
  title: Rename inconsistent private helper methods
  evidence: src/Legacy/Helpers.php:1-400
  domain: php
  severity: 1
  impact: 1
  effort: 4
  confidence: 0.6
  roi_score: 0.15  # (1 * 1 * 0.6) / 4
  remediation: Optional cleanup; defer behind higher-ROI work.
  tags: [php, style, report]
```

### Two scans merged into one finding

_When: A security scan and a correctness scan both flag the same line_

```yaml version=7.4
# deduped: same root cause, evidence unioned, highest severity kept
- id: AUD-SEC-002
  title: Unvalidated + unescaped request input in report filter
  evidence: src/Report/Filter.php:52   # from both the security and correctness scans
  domain: security
  severity: 4
  impact: 4
  effort: 2
  confidence: 0.9
  roi_score: 7.2   # (4 * 4 * 0.9) / 2
  remediation: Validate and parameterize per security/sql-injection-prevention.
  tags: [security, correctness, report]
```

### Evidence redacts a committed secret

_When: The flagged line contains a live credential that must not reach the report_

```yaml version=7.4
- id: AUD-SEC-003
  title: Hard-coded API key committed in config
  evidence: config/services.php:14   # value redacted, not pasted
  domain: security
  severity: 5
  impact: 4
  effort: 1
  confidence: 1.0
  roi_score: 20.0  # (4 * 5 * 1.0) / 1
  remediation: Rotate the key and move it to an env var; never paste it into the report.
  tags: [security, secrets, report]
```

## BAD

```yaml version=7.4
# Broken: no id, no path:line evidence, no ratings, effort 0 divides by zero.
- title: There is probably SQL injection somewhere
  domain: security
  severity: critical
  remediation: Fix it.
```

## WHY

The good finding is verifiable (path:line), calibrated (1-5 ratings plus a 0.5-1.0
confidence), sortable (a numeric roi_score), and actionable (a cross-linked
remediation). The wrong one has no id, no locatable evidence, an inflated
string severity, and a zero/absent effort that breaks the ROI formula — it cannot
be triaged or fixed.
