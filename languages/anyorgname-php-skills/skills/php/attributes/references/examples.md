---
parent-skill: attributes
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/php/attributes/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Declare and read a route attribute

_A framework maps controller methods to routes using a native attribute read via Reflection._

## GOOD

```php version=8.1
#[Attribute(Attribute::TARGET_METHOD)]
final class Route
{
    public function __construct(
        public string $path,
        public string $method = 'GET',
    ) {}
}

final class UserController
{
    #[Route('/users/{id}', method: 'GET')]
    public function show(int $id): Response { /* ... */ }
}

// Read it back at boot:
$ref = new ReflectionMethod(UserController::class, 'show');
foreach ($ref->getAttributes(Route::class) as $attr) {
    $route = $attr->newInstance(); // typed Route instance
    $router->add($route->method, $route->path, [UserController::class, 'show']);
}
```

## Edge Cases

### Repeatable attribute for multiple middleware

_When: The same attribute may appear more than once on an element_

```php version=8.1
#[Attribute(Attribute::TARGET_METHOD | Attribute::IS_REPEATABLE)]
final class Middleware
{
    public function __construct(public string $name) {}
}
```

## BAD

```php version=8.1
// Reads raw arguments and never runs the constructor — no defaults, no types
foreach ($ref->getAttributes(Route::class) as $attr) {
    ['path' => $path] = $attr->getArguments(); // 'method' default is missing
    $router->add('GET', $path, ...);
}
```

## WHY

`getAttributes()` returns `ReflectionAttribute` reflectors; only `newInstance()`
runs the constructor so defaults like `method = 'GET'` and type coercion apply.
Reading `getArguments()` gives a loose array that silently drops defaults.
