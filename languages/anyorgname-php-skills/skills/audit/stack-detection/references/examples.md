---
parent-skill: stack-detection
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/audit/stack-detection/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Evidence-tagged stack profile plus a drift finding

_A brownfield repo declares a wide PHP range but its lock and CI run a newer
version, and a legacy Bitrix module hides inside a Laravel app. Recon must emit an
evidence-tagged stack profile and raise a finding for the version drift._

## GOOD

```yaml version=8.2
# stack-detected profile (every field cites path:line)
php:        "8.2"          # composer.lock:41 (resolved); ci.yml:12 (matrix)
frameworks:
  - laravel: "10.48"       # composer.lock:920
  - bitrix:  "legacy"      # bitrix/modules/main/.../version.php:3
confidence: high           # source is composer.lock

# finding raised during recon
- id: AUD-STACK-001
  title: composer.json PHP range understates the runtime
  evidence: composer.json:7 declares ">=7.4"; composer.lock:41 resolves 8.2
  domain: stack
  severity: 2
  impact: 3
  confidence: 0.95
  effort: 1
  roi_score: 5.7            # (impact 3 * severity 2 * confidence 0.95) / effort 1
  remediation: |
    Tighten the composer.json constraint to "^8.2" so tooling targets the real runtime.
  tags: [drift, report]
```

## Edge Cases

### No composer.lock committed

_When: The repo ships composer.json only, so resolved versions are unknown_

```yaml version=8.2
php:        "8.1"        # ci.yml:12 (runtime); composer.json:7 hint ">=7.4"
confidence: medium       # no lock — confirmed from CI, not resolved
- id: AUD-STACK-002
  title: composer.lock is not committed
  evidence: repository root has composer.json but no composer.lock
  domain: stack
  severity: 3
  impact: 3
  confidence: 0.9
  effort: 1
  roi_score: 8.1
  remediation: Commit composer.lock so builds and audits pin resolved versions.
  tags: [report]
```

## BAD

```yaml version=8.2
# unsourced guess — no path:line evidence, trusts the loose range and the README
php:        "7.4"           # taken from composer.json range, not the lock
frameworks: [laravel]       # stopped at the primary; missed the Bitrix module
# finding with no evidence pointer — will be dropped by the report stage
- id: AUD-STACK-003
  title: old PHP
  severity: 3
```

## WHY

The good profile reads the resolved version from composer.lock, confirms it against
CI, records the hidden Bitrix stack, cites `path:line` for every field, and raises a
fully-scored finding with an ROI. The wrong version trusts the loose range, misses
the secondary framework, and writes a finding with no evidence, which the pipeline
discards because a finding without evidence is not a finding.
