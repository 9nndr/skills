---
parent-skill: php
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/audit/php/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: AUD-PHP findings with evidence and ROI ranking

_A PHP 7.4 shop is being audited ahead of an 8.0 upgrade. The scan finds a removed
function call and low strict_types coverage, and emits ranked AUD-PHP findings._

## GOOD

```php version=7.4
# Evidence gathered from the real repo (excludes vendor/):
#   src/Report/CsvExporter.php:52   ->  while (list($k, $v) = each($rows)) { ... }
#   grep declare(strict_types=1): 12 of 210 source files
```
```yaml version=7.4
# Ranked AUD-PHP findings.
- id: AUD-PHP-001
  title: each() removed in PHP 8.0 blocks the upgrade
  evidence: src/Report/CsvExporter.php:52
  domain: php
  severity: 5     # hard fatal on 8.0
  impact: 4       # export path used by every scheduled report
  effort: 1       # rewrite as foreach
  confidence: 1.0 # confirmed by Rector --dry-run
  roi_score: 20.0 # (4 * 5 * 1.0) / 1
  remediation: Replace each() with foreach per php/migrate-php74-to-php80.
  tags: [php, removed-api, report]
- id: AUD-PHP-002
  title: strict_types coverage is 6 percent (12/210 files)
  evidence: composer.json:14, src/ (198 files)
  domain: php
  severity: 2
  impact: 3
  effort: 4       # untested legacy modules
  confidence: 0.8
  roi_score: 1.2  # (3 * 2 * 0.8) / 4
  remediation: Enable strict_types file-by-file behind tests.
  tags: [php, strict-types, report]
```

## Edge Cases

### A soft-deprecation that still runs ranks lower than a removal

_When: The symbol emits a notice on the target version but does not fatal_

```yaml version=8.2
- id: AUD-PHP-007
  title: Dynamic property assignment deprecated in 8.2
  evidence: src/Model/LegacyOrder.php:31
  domain: php
  severity: 2     # notice, not fatal
  impact: 2
  effort: 2
  confidence: 0.9
  roi_score: 1.8  # (2 * 2 * 0.9) / 2
  remediation: Declare the property or add #[\AllowDynamicProperties].
  tags: [php, deprecated, report]
```

## BAD

```php version=7.4
# No evidence, no ratings, effort 0 divides by zero — not a usable finding.
- title: The code is old and uses deprecated stuff
  domain: php
  severity: critical
  remediation: Upgrade everything.
```

## WHY

The good findings cite exact `path:line` evidence, carry calibrated 1-5 ratings plus
a 0.5-1.0 confidence, and produce a numeric roi_score that correctly ranks the
one-line each() fix (20.0) far above the sprawling strict_types work (1.2). The
wrong finding has no id, no locatable evidence, an inflated string severity, and a
missing effort that breaks the ROI formula, so it cannot be triaged or handed off.
