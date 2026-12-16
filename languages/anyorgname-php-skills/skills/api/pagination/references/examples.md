---
parent-skill: pagination
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/api/pagination/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Cursor pagination with a clamped size versus fragile deep offset

_A feed endpoint pages by keyset cursor with a capped size, contrasted with unbounded deep offset._

## GOOD

```php version=8.1
// GET /v1/orders?after=<cursor>&per_page=20
$size   = min((int) ($req->query('per_page', 20)), 100);   // clamp to max
$cursor = Cursor::decode($req->query('after'));            // untrusted -> validated

$rows = $qb->where('o.tenantId = :t')->setParameter('t', $tenantId) // re-scope
    ->andWhere('o.id > :c')->setParameter('c', $cursor?->id ?? 0)
    ->orderBy('o.id', 'ASC')->setMaxResults($size + 1)      // +1 to detect more
    ->getQuery()->getResult();

$hasMore = count($rows) > $size;
$page    = array_slice($rows, 0, $size);
return ['data' => $page, 'meta' => [
    'has_more' => $hasMore,
    'next' => $hasMore ? '/v1/orders?after=' . Cursor::encode(end($page)) : null,
]];
```

## BAD

```php version=8.1
// GET /v1/orders?page=5000&per_page=1000000
$page = (int) $req->query('page');
$per  = (int) $req->query('per_page');          // unbounded — can be a million
return Order::query()
    ->offset($page * $per)->limit($per)          // deep offset scans and discards
    ->get();                                     // drifts under concurrent inserts
```

## WHY

The good version clamps the page size, treats the cursor as untrusted, re-applies
the tenant scope, and keyset-seeks by an indexed id with a +1 has_more probe. The
wrong version trusts an unbounded per_page, uses deep offset (scan-and-discard,
slow), and drifts (skips/duplicates rows) when data changes between pages.
