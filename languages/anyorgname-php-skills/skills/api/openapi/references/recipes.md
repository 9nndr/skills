---
parent-skill: openapi
purpose: recipes
layer: 2
load-when: Agent follows a step-by-step procedure within the skill
---
<!-- generated: do not edit — source: knowledge/atoms/api/openapi/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Recipes: OpenAPI 3 for PHP APIs

## Recipe: Code First Spec

1. Require `zircote/swagger-php`, add a root `#[OA\Info]` attribute, and annotate each
controller action with `#[OA\Get]`/`#[OA\Post]`, parameters, and response schemas.
   - Verify: The controllers carry OA attributes describing every public operation.
2. Run the swagger-php scanner to emit `openapi.json`/`openapi.yaml`, commit it, and
serve Swagger UI or Redoc from a docs route pointed at the generated file.
   - Verify: The docs route renders Swagger UI listing every annotated operation.
3. Add a CI step that regenerates the spec and diffs it against the committed copy
(failing on mismatch), and enable request validation against the spec in tests.
   - Verify: CI fails when code and spec diverge, and request-validation tests pass against the spec.

## Recipe: Contract First Spec

1. Hand-write `openapi.yaml` with paths, `components.schemas`, and securitySchemes,
then review it with consumers and lint it (spectral) before any code is written.
   - Verify: The spec lints clean and consuming teams have signed off on the contract.
2. Generate server interface stubs and client SDKs from the spec with openapi-generator
so both sides implement to the same reviewed contract.
   - Verify: Generated server stubs compile and a generated client can call the documented operations.
3. Validate incoming requests against the committed spec with middleware, and add a CI
contract-diff step that fails on any breaking change to the current major version.
   - Verify: Non-conforming requests are rejected and CI blocks breaking changes to the published contract.
