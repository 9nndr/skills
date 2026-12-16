---
parent-skill: routing
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/slim/routing/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A named route returning a PSR-7 JSON response

_A route reads a constrained id placeholder and returns JSON through the response object._

## GOOD

```php version=7.4
$app->addRoutingMiddleware();
$app->addErrorMiddleware(true, true, true);

$app->get('/user/{id:[0-9]+}', function ($request, $response, $args) {
    $response->getBody()->write(json_encode(['id' => (int) $args['id']]));
    return $response->withHeader('Content-Type', 'application/json');
})->setName('user.show');
```

## BAD

```php version=7.4
// echo bypasses PSR-7; withHeader result discarded; no constraint or name.
$app->get('/user/{id}', function ($request, $response, $args) {
    $response->withHeader('Content-Type', 'application/json'); // lost
    echo json_encode(['id' => $args['id']]);
});
```

## WHY

The good handler writes to the response body, reassigns the immutable withHeader() result, constrains the placeholder to digits, and names the route. The wrong version echoes (bypassing PSR-7), discards the withHeader() return value, and leaves the placeholder unconstrained and unnamed.
