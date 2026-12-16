---
parent-skill: dependency-injection
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/symfony/dependency-injection/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Constructor autowiring instead of container access

_A service needs a mailer and an API key; wire them via the container the idiomatic way._

## GOOD

```php version=8.2
final class NotificationService
{
    public function __construct(
        private readonly MailerInterface $mailer,
        #[Autowire('%env(NOTIFY_API_KEY)%')] private readonly string $apiKey,
    ) {}
}
// services.yaml only needs autowiring defaults — no per-service block.
```

## Edge Cases

### Interface with several implementations

_When: Two services implement the same interface and you need a specific one_

```php version=8.2
public function __construct(
    #[Autowire(service: 'app.notifier.sms')] private readonly Notifier $notifier,
) {}
```

### Collecting every implementation

_When: You want all strategies, not one_

```php version=8.2
public function __construct(
    #[AutowireIterator(Notifier::class)] private readonly iterable $notifiers,
) {}
```

## BAD

```php version=8.2
final class NotificationService
{
    public function __construct(private readonly ContainerInterface $container) {}

    public function send(): void
    {
        // hidden dependency, no compile-time check, breaks autowiring
        $mailer = $this->container->get(MailerInterface::class);
    }
}
```

## WHY

Constructor autowiring makes dependencies explicit, type-checked at compile time, and
testable with a plain mock. Injecting the container hides what the class needs, defeats
container compilation checks, and cannot fetch private services by id.
