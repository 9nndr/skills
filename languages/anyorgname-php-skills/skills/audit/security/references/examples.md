---
parent-skill: security
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/audit/security/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: AUD-SEC findings with evidence, OWASP, and ROI

_A security audit of a PHP shop finds request input concatenated into SQL and a live
Stripe key committed to config. Both are recorded as OWASP-mapped, ranked findings._

## GOOD

```php version=7.4
# Evidence traced source -> sink in the real repo (vendor/ excluded):
#   src/Controller/SearchController.php:41
#     $q = $_GET['q'];
#     $rows = $db->query("SELECT * FROM products WHERE name LIKE '%$q%'"); // tainted -> raw SQL
#   config/services.php:12  ->  'stripe_key' => 'sk_live_51H...redacted'   // live secret
```
```yaml version=7.4
# Ranked AUD-SEC findings.
- id: AUD-SEC-001
  title: SQL injection in product search (A03)
  evidence: src/Controller/SearchController.php:41
  owasp: A03-Injection
  domain: security
  severity: 5     # unauthenticated, public endpoint
  impact: 5       # full products table exfiltration
  effort: 2       # switch to a bound parameter
  confidence: 0.95
  roi_score: 11.88 # (5 * 5 * 0.95) / 2
  remediation: Bind the term via security/sql-injection-prevention.
  tags: [sql, injection, report]
- id: AUD-SEC-002
  title: Live Stripe secret key committed (A05)
  evidence: config/services.php:12 (value masked sk_live_51H...)
  owasp: A05-Misconfiguration
  domain: security
  severity: 5
  impact: 4
  effort: 1       # rotate + move to env
  confidence: 1.0
  roi_score: 20.0 # (4 * 5 * 1.0) / 1
  remediation: Rotate the key, move to env, scrub history; see security/owasp-top-10-php.
  tags: [secrets, report]
```

## Edge Cases

### A bound ORM call that must not be flagged

_When: Input flows into a query builder that binds parameters, so there is no injection_

```php version=8.2
# NOT a finding — the builder binds $name as a parameter.
$products = Product::where('name', 'like', "%{$request->q}%")->get();
# Confidence in an "injection" finding here is 0; do not raise one.
```

## BAD

```php version=7.4
# No evidence, no OWASP mapping, secret pasted in the clear, effort 0.
- title: There is SQL injection and a leaked key
  domain: security
  severity: critical
  note: key is sk_live_EXAMPLE_REDACTED
  remediation: Fix it.
```

## WHY

The good findings cite exact source-to-sink evidence, map to OWASP categories,
mask the secret value, carry calibrated exploitability-weighted severity, and produce
a numeric roi_score that ranks the one-line secret rotation (20.0) above the injection
fix (11.88). The wrong finding has no id, no locatable evidence, no OWASP mapping,
pastes the live key in the clear (a fresh leak), and a missing effort that breaks ROI.
