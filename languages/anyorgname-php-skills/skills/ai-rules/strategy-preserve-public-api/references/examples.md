---
parent-skill: strategy-preserve-public-api
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/ai-rules/strategy-preserve-public-api/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Extend a public method additively, not by breaking it

_A published service method formats a price. The task is to support an optional
currency without breaking the many existing callers that pass only an amount._

## GOOD

```php version=8.2
// Additive: new parameter is optional with a default, so every existing call
// like format(1000) keeps working unchanged.
public function format(int $amountCents, string $currency = 'USD'): string
{
    return sprintf('%s %.2f', $currency, $amountCents / 100);
}
```

## BAD

```php version=8.2
// Breaking: currency is now required and the parameters are reordered, so every
// existing caller that did format(1000) is instantly broken.
public function format(string $currency, int $amountCents): string
{
    return sprintf('%s %.2f', $currency, $amountCents / 100);
}
```

## WHY

The additive version adds currency as a trailing optional parameter, preserving
the contract so no caller changes. The wrong version makes currency required and
reorders the arguments, breaking every existing call at once — the classic way an
innocent enhancement becomes a widespread outage.
