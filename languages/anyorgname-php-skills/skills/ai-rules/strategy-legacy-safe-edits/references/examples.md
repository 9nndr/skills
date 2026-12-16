---
parent-skill: strategy-legacy-safe-edits
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-legacy-safe-edits/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Fix a legacy bug without modernizing it

_A bug lives in an old procedural CMS helper running on PHP 7.4. The task is to fix
the bug only._

## GOOD

```php version=8.2
// Legacy PHP 7.4 file. Change only the buggy comparison; keep the old style.
function is_active($row) {
-    if ($row['ACTIVE'] = 'Y') {   // bug: assignment, not comparison
+    if ($row['ACTIVE'] === 'Y') { // fix: strict comparison, same old idiom
        return true;
    }
    return false;
}
```

## BAD

```php version=8.2
// Modernized in place on a PHP 7.4 runtime: enum + match + typed return.
// This fails to parse on 7.4 and rewrites far more than the task asked.
function is_active(array $row): bool {
    return match ($row['ACTIVE'] ?? null) {
        Status::Active => true,
        default => false,
    };
}
```

## WHY

The disciplined patch fixes exactly the buggy operator in the legacy idiom, stays
valid on PHP 7.4, and is trivially reversible. The wrong version modernizes in
place with PHP 8 constructs the old runtime cannot parse, turning a one-line fix
into a fatal deploy error and an unreviewable rewrite.
