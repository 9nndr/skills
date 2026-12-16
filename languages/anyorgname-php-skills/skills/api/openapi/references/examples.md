---
parent-skill: openapi
purpose: examples
layer: 2
load-when: Agent needs a concrete, contrastive code example
---
<!-- generated: do not edit — source: knowledge/atoms/api/openapi/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Canonical Example: A code-first operation described with swagger-php attributes over a DTO

_Describe a GET operation with zircote/swagger-php attributes, referencing a
response DTO schema and a declared bearer security scheme, so the spec is
generated from code without leaking internal entity fields._

## GOOD

```php version=8.1
#[OA\Info(title: 'Orders API', version: '1.0.0')]
#[OA\SecurityScheme(
    securityScheme: 'bearerAuth', type: 'http', scheme: 'bearer', bearerFormat: 'JWT'
)]
final class OrderController
{
    #[OA\Get(
        path: '/v1/orders/{id}',
        security: [['bearerAuth' => []]],
        parameters: [new OA\Parameter(
            name: 'id', in: 'path', required: true, schema: new OA\Schema(type: 'integer')
        )],
        responses: [
            new OA\Response(response: 200, description: 'Order',
                content: new OA\JsonContent(ref: '#/components/schemas/OrderResource')),
            new OA\Response(response: 404, description: 'Not found'),
        ],
    )]
    public function show(int $id): OrderResource
    {
        return OrderResource::fromModel(Order::findOrFail($id)); // DTO, not the entity
    }
}

#[OA\Schema(schema: 'OrderResource')]
final class OrderResource
{
    #[OA\Property(type: 'integer')] public int $id;
    #[OA\Property(type: 'string')] public string $status;   // only public fields
}
```

## Edge Cases

### Contract-first equivalent authored as YAML before any code

_When: External consumers must agree on the interface before implementation exists_

```yaml version=8.1
paths:
  /v1/orders/{id}:
    get:
      security: [{ bearerAuth: [] }]
      parameters:
        - { name: id, in: path, required: true, schema: { type: integer } }
      responses:
        '200':
          content:
            application/json:
              schema: { $ref: '#/components/schemas/OrderResource' }
```

## BAD

```php version=8.1
final class OrderController
{
    #[OA\Get(
        path: '/orders/{id}',                              // no version in the path
        responses: [ new OA\Response(response: 200, description: 'ok',
            // documents the raw entity: leaks password_hash, deleted_at, FKs
            content: new OA\JsonContent(ref: '#/components/schemas/Order')) ],
    )]
    public function show(int $id): Order                    // no security scheme declared
    {
        return Order::findOrFail($id);
    }
}
```

## WHY

The good version generates the spec from a response DTO (so only public fields
appear), versions the path, and references a declared bearer scheme so clients can
authenticate. The wrong version documents the ORM entity directly — leaking
internal columns — omits the security scheme, and has no version, so any entity
refactor becomes a silent breaking change.
