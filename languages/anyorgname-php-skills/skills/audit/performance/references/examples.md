---
parent-skill: performance
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/audit/performance/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: AUD-PERF findings with metrics and ROI ranking

_A performance audit of a PHP shop profiles the product-list endpoint and finds an
N+1 on the category relation and an uncached price calculation, recorded as ranked
AUD-PERF findings._

## GOOD

```php version=7.4
# Measured on the /products endpoint (debug bar + EXPLAIN):
#   src/Controller/ProductController.php:34  ->  foreach ($products as $p) { echo $p->category->name; }
#   query log: 1 + 60 queries (N+1 on category), page time 820ms
```
```yaml version=7.4
# Ranked AUD-PERF findings.
- id: AUD-PERF-001
  title: N+1 on category relation in product list
  evidence: src/Controller/ProductController.php:34
  metric: 61 queries per request (1 + 60), 820ms
  domain: performance
  severity: 4     # user-facing latency on a top endpoint
  impact: 5       # highest-traffic page
  effort: 1       # add with('category')
  confidence: 1.0 # confirmed in the query log
  roi_score: 20.0 # (5 * 4 * 1.0) / 1
  remediation: Eager-load category; cache-free root-cause fix.
  tags: [performance, n+1, report]
- id: AUD-PERF-002
  title: Price rules recomputed per request
  evidence: src/Pricing/PriceCalculator.php:88
  metric: 140ms per request, identical inputs across requests
  domain: performance
  severity: 3
  impact: 4
  effort: 2       # cache with a 5-minute TTL, invalidate on rule change
  confidence: 0.8
  roi_score: 4.8  # (4 * 3 * 0.8) / 2
  remediation: Cache the computed rules per databases/redis with event invalidation.
  tags: [performance, cache, report]
```

## Edge Cases

### Do not cache over a broken query — fix the root cause first

_When: The slow path is an N+1, so caching would hide the defect and still miss on cold cache_

```php version=8.2
# NOT a caching finding — this is an N+1 to eager-load, then cache only if needed.
# roi favours the one-line with('category') fix over a cache with invalidation cost.
$products = Product::with('category')->paginate(20); // fix, don't cache the N+1
```

## BAD

```php version=7.4
# No metric, no call site, effort 0 divides by zero — not a usable finding.
- title: The product page feels slow
  domain: performance
  severity: critical
  remediation: Add caching everywhere.
```

## WHY

The good findings cite the exact call site plus a measured metric (query count,
timing), carry calibrated ratings, and produce a numeric roi_score that ranks the
one-line N+1 fix (20.0) above the caching work (4.8) — and the fix is a root-cause
eager-load, not a cache over a broken query. The wrong finding has no id, no metric,
no locatable evidence, and a missing effort that breaks the ROI formula.
