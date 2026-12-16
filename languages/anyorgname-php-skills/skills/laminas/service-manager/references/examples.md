---
parent-skill: service-manager
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/laminas/service-manager/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A factory that injects a dependency vs an invokable that cannot

_A UserService needs a UserRepository injected by the container._

## GOOD

```php version=8.1
use Laminas\ServiceManager\Factory\FactoryInterface;
use Psr\Container\ContainerInterface;

final class UserServiceFactory implements FactoryInterface
{
    public function __invoke(ContainerInterface $container, $name, ?array $options = null): UserService
    {
        return new UserService($container->get(UserRepository::class));
    }
}

// module.config.php
return [
    'service_manager' => [
        'factories' => [
            UserService::class => UserServiceFactory::class,
        ],
    ],
];
```

## BAD

```php version=8.1
// UserService requires a UserRepository, but invokables construct with no args,
// so resolving it throws ArgumentCountError.
return [
    'service_manager' => [
        'invokables' => [
            UserService::class => UserService::class,
        ],
    ],
];
```

## WHY

The factory receives the PSR-11 container and injects the `UserRepository`, honoring
that dependency's own wiring. The invokable form constructs `UserService` with no
arguments, so the required repository is never supplied and resolution fails at runtime.
