---
parent-skill: framework-structure
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/spiral/framework-structure/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A stateless singleton registered via bootloader

_A Spiral bootloader registers a stateless service that is safe under a long-running worker._

## GOOD

```php version=8.1
final class ReportBootloader extends Bootloader
{
    public function defineSingletons(): array
    {
        // Stateless singleton: no request data stored on the instance
        return [ReportService::class => ReportService::class];
    }
}
```

## Edge Cases

### Needs request-scoped data

_When: The service must read the current request_

```php version=8.1
// Inject the request per call instead of caching it on the singleton
public function build(ServerRequestInterface $request): Report { /* ... */ }
```

## BAD

```php version=8.1
final class ReportService
{
    private array $currentUser = [];   // leaks across requests in a worker
    public function setUser(array $u): void { $this->currentUser = $u; }
}
```

## WHY

The good version keeps the singleton stateless, so the persistent RoadRunner worker
can reuse it safely. The wrong version stores the current user on the singleton, so
the next request in the same worker sees the previous user's data.
