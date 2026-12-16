---
parent-skill: dependency-injection
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/spiral/dependency-injection/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Bind an interface and inject it by constructor

_A Spiral service depends on an interface bound in a bootloader and injected by the container._

## GOOD

```php version=8.1
final class NotificationBootloader extends Bootloader
{
    public function defineBindings(): array
    {
        return [MailerInterface::class => SmtpMailer::class];
    }
}

final class SignupService
{
    public function __construct(private readonly MailerInterface $mailer) {}
}
```

## Edge Cases

### Stateless singleton

_When: The service holds no per-request state_

```php version=8.1
public function defineSingletons(): array
{
    return [MailerInterface::class => SmtpMailer::class];
}
```

## BAD

```php version=8.1
final class SignupService
{
    public function __construct(private ContainerInterface $c) {}
    public function register(): void
    {
        // service location hides the real dependency and is hard to test
        $mailer = $this->c->get(MailerInterface::class);
    }
}
```

## WHY

The good version depends on the interface through the constructor, so the dependency
is explicit and swappable. The wrong version injects the container and pulls the
service at runtime (service location), hiding the dependency and defeating autowiring.
