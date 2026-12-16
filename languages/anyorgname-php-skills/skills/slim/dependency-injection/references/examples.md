---
parent-skill: dependency-injection
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/slim/dependency-injection/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Register a container and inject a controller

_A container binds a repository interface and an invokable controller receives it._

## GOOD

```php version=7.4
use DI\ContainerBuilder;
use Slim\Factory\AppFactory;

$builder = new ContainerBuilder();
$builder->addDefinitions([
    UserRepositoryInterface::class => DI\autowire(DbUserRepository::class),
]);
$container = $builder->build();

AppFactory::setContainer($container);   // before create()
$app = AppFactory::create();
$app->get('/users', ListUsers::class);  // resolved from container

final class ListUsers {
    public function __construct(private UserRepositoryInterface $repo) {}
    public function __invoke($request, $response) {
        $response->getBody()->write(json_encode($this->repo->all()));
        return $response->withHeader('Content-Type', 'application/json');
    }
}
```

## BAD

```php version=7.4
$app = AppFactory::create();
AppFactory::setContainer($container);   // too late, ignored

final class ListUsers {
    public function __construct(private ContainerInterface $c) {}  // service locator
    public function __invoke($request, $response) {
        $repo = $this->c->get(UserRepositoryInterface::class);     // hidden dependency
        $response->getBody()->write(json_encode($repo->all()));
        return $response;
    }
}
```

## WHY

The good version sets the container before create() (so class-name handlers resolve), binds the interface, and injects the concrete repository through the constructor. The wrong version sets the container too late (ignored), injects the whole container, and pulls the service inside the method, hiding the real dependency (service locator).
