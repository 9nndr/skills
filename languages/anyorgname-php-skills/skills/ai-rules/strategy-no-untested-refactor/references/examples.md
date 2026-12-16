---
parent-skill: strategy-no-untested-refactor
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-no-untested-refactor/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Characterize before refactoring an untested service

_An untested pricing service is to be refactored for readability with no behavior
change intended._

## GOOD

```php version=8.2
// Step 1: pin current behavior with a characterization test (runs against the
// ORIGINAL code and passes before any refactor).
public function test_total_matches_current_behavior(): void
{
    $svc = new PricingService();
    self::assertSame(107.0, $svc->total(100.0, 0.07));
}
// Step 2: only now refactor internals; re-run this test and confirm it is still green.
```

## BAD

```php version=8.2
// Refactor the untested service immediately, promising tests "later".
// No baseline exists, so a rounding change from 107.0 to 107.01 ships unnoticed.
public function total(float $amount, float $rate): float
{
    return round($amount * (1 + $rate), 2); // subtle behavior change, undetected
}
```

## WHY

The disciplined path writes a characterization test against the original code
first, so any behavior drift during the refactor turns the test red. The wrong
path refactors blind with no oracle, so a subtle rounding change ships silently.
