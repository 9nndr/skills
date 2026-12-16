---
parent-skill: laravel
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/audit/laravel/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Evidence-backed Laravel findings ranked by ROI

_A brownfield Laravel 11 app commits a real .env, runs a sync queue in production, and
has an N+1 on the orders index. The audit must emit ROI-ranked findings, not prose._

## GOOD

```php version=8.2
// FINDINGS (sorted by roi_score desc). roi_score = (impact*severity*confidence)/effort
//
// - id: AUD-LARAVEL-001
//   title: Real database password committed in .env
//   evidence: .env:14   // DB_PASSWORD present (value redacted)
//   domain: laravel
//   severity: 5  impact: 5  effort: 1  confidence: 1.0
//   roi_score: (5*5*1.0)/1 = 25.0
//   remediation: git-ignore .env, ROTATE the exposed credential, read via config().
//   tags: [env, secrets, security]
//
// - id: AUD-LARAVEL-002
//   title: QUEUE_CONNECTION=sync in production config
//   evidence: config/queue.php:16, .env.production:31
//   domain: laravel
//   severity: 4  impact: 4  effort: 2  confidence: 0.9
//   roi_score: (4*4*0.9)/2 = 7.2
//   remediation: Use redis/sqs and a supervised worker (see laravel/queues).
//   tags: [queue, sync, production]
//
// - id: AUD-LARAVEL-003
//   title: N+1 loading customer per order on the index (measured 51 queries)
//   evidence: app/Http/Controllers/OrderController.php:39
//   domain: laravel
//   severity: 3  impact: 4  effort: 1  confidence: 0.95
//   roi_score: (4*3*0.95)/1 = 11.4
//   remediation: Eager-load with Order::with('customer') (see laravel/eloquent-relationships).
//   tags: [n+1, eloquent, performance]
```

## Edge Cases

### A sync queue that is only local, not production

_When: QUEUE_CONNECTION=sync appears in a developer's local .env but prod uses redis_

```php version=8.2
// Not emitted as critical: config/queue.php default is redis and
// .env.production sets QUEUE_CONNECTION=redis. The local sync value is fine.
// grep confirms: .env (local) -> sync ; .env.production -> redis
```

## BAD

```php version=8.2
// "This Laravel app has some security and performance issues. The .env looks
//  risky, queues might be misconfigured, and there are probably N+1 queries.
//  Password is DB_PASSWORD=hunter2 so change that."
//
// No ids, no path:line, no severity/impact/effort, no roi_score, no ordering,
// and it re-leaks the live secret in the report.
```

## WHY

The good output is discrete findings, each with a stable id, path:line evidence, a
redacted secret, calibrated 1-5 axes, a computed roi_score, and remediation linking to
the fix skill — sorted so the leaked credential (roi 25) leads. The wrong output is
unverifiable prose with no evidence, no ranking, and it reprints the live password,
re-leaking the very secret it flags. The edge case shows not raising a production finding
when only the local config is sync.
