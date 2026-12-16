---
parent-skill: psr7-http-messages
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/psr/psr7-http-messages/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: Build a response honoring PSR-7 immutability

_A handler reads a PSR-7 request and returns a JSON response._

## GOOD

```php version=8.1
public function handle(ServerRequestInterface $request): ResponseInterface
{
    $data = json_decode((string) $request->getBody(), true);

    $response = $this->responseFactory->createResponse(200);
    $response->getBody()->write(json_encode(['ok' => true]));

    return $response->withHeader('Content-Type', 'application/json');
}
```

## Edge Cases

### Reading a header case-insensitively

_When: The client may send the header in any casing_

```php version=8.1
$type = $request->getHeaderLine('Content-Type');
```

## BAD

```php version=8.1
public function handle(ServerRequestInterface $request): ResponseInterface
{
    $response = $this->responseFactory->createResponse(200);
    // return value of withHeader() is discarded -> header is lost
    $response->withHeader('Content-Type', 'application/json');

    return $response;
}
```

## WHY

PSR-7 messages are immutable, so `withHeader()` returns a new instance. The good code
captures and returns that instance, so the `Content-Type` header is present. The wrong
code ignores the return value, so the original header-less response is returned and the
client gets no content type.
