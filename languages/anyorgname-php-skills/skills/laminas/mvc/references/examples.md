---
parent-skill: mvc
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/laminas/mvc/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A minimal module.config.php wiring route, controller, and service

_A User module maps GET /user/:id to a controller action backed by a service._

## GOOD

```php version=8.1
// module/User/config/module.config.php
use Laminas\Router\Http\Segment;
use Laminas\ServiceManager\Factory\InvokableFactory;

return [
    'router' => [
        'routes' => [
            'user/view' => [
                'type' => Segment::class,
                'options' => [
                    'route' => '/user/:id',
                    'constraints' => ['id' => '[0-9]+'],
                    'defaults' => [
                        'controller' => \User\Controller\UserController::class,
                        'action' => 'view',
                    ],
                ],
            ],
        ],
    ],
    'controllers' => [
        'factories' => [
            \User\Controller\UserController::class => \User\Controller\UserControllerFactory::class,
        ],
    ],
    'service_manager' => [
        'factories' => [
            \User\Service\UserRepository::class => InvokableFactory::class,
        ],
    ],
];
```

## BAD

```php version=8.1
// Controller built without a factory: it cannot receive dependencies,
// so the action reaches for the service manager instead (service location).
return [
    'controllers' => [
        'invokables' => [
            \User\Controller\UserController::class => \User\Controller\UserController::class,
        ],
    ],
];
```

## WHY

The good config registers the controller with a factory so its `UserRepository`
dependency is injected, and the `Segment` route constrains `:id` to digits. The
wrong config uses an invokable with no factory, forcing the controller to locate
services at runtime and defeating type-safe dependency injection.
