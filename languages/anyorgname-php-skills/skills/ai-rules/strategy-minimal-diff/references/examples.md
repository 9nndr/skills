---
parent-skill: strategy-minimal-diff
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-minimal-diff/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Fix one bug with a targeted edit, not a rewrite

_A single method has an off-by-one bug. The request is to fix the bug and nothing
else._

## GOOD

```php version=8.2
// Only the buggy line changes; everything else is byte-for-byte identical.
public function lastPage(int $total, int $perPage): int
{
-    return intdiv($total, $perPage);
+    return (int) ceil($total / $perPage);
}
```

## BAD

```php version=8.2
// Whole method rewritten and restyled: renamed params, added a guard the
// request never asked for, reformatted braces — the one-line fix is buried.
public function lastPage(int $totalItems, int $itemsPerPage): int {
    if ($itemsPerPage <= 0) {
        throw new InvalidArgumentException('perPage must be positive');
    }
    return (int) ceil($totalItems / $itemsPerPage);
}
```

## WHY

The disciplined edit changes exactly the buggy line, so the reviewer sees the fix
and git blame stays intact. The rewrite mixes in a rename, an unrequested guard,
and brace restyling, inflating review surface and risking regressions the request
never authorized.
