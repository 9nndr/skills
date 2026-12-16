---
parent-skill: openapi
purpose: decision-engine
layer: 1
load-when: Agent must choose between implementation approaches
---
<!-- generated: do not edit — source: knowledge/atoms/api/openapi/ -->
<!-- schema: atomVersion=3 skillVersion=2 graphVersion=1 -->
<!-- compile: @php-skills/compiler v1.0.0 (deterministic build) -->

# Decision Engine: OpenAPI 3 for PHP APIs

> Walk this engine before choosing an implementation path.

## Decision Tree

```text
Do external teams or public clients depend on a stable, reviewed interface before
the code exists, or does one team own both the API and its consumers?

├── One team owns the API and its clients: → code-first — annotate controllers with zircote/swagger-php attributes and generate
the spec from code in CI so it stays in sync with the implementation.

├── External or cross-team consumers need a frozen contract: → contract-first — hand-author and review the spec before coding, publish it, and
generate server stubs and client SDKs from it so all sides build to one agreement.

├── Large existing API with no spec yet: → hybrid — generate a first draft from attributes to capture the current surface,
then hand-curate the spec and gate future changes with spec validation in CI.

└── Interface is GraphQL, gRPC, or internal RPC: → no OpenAPI — use the protocol's own contract (GraphQL SDL, protobuf/gRPC) instead
of forcing a REST description onto a non-REST interface.

```

## Priority Matrix

| Rank | Option | Choose when | Avoid when |
| --- | --- | --- | --- |
| 1 | Contract-first | External or multiple internal teams consume the API and need a stable, reviewed<br>interface to build against before the implementation exists. | A single team owns both the API and its only client and wants the code to remain<br>the source of truth with zero manual spec upkeep. |
| 2 | Code-first (swagger-php) | One team owns the API and its clients and wants the spec generated from<br>controller attributes so it never drifts from the implementation. | Consumers must agree on the contract before code is written, or the spec must be<br>reviewable independently of implementation details. |
| 3 | Hybrid (generate then curate) | A large existing API has no spec and you need to capture its surface quickly, then<br>progressively harden and hand-curate the contract. | You are starting a new API, where committing to contract-first or code-first from<br>day one avoids reconciling two sources later. |

## Decision Table

| Condition | Action | Verify |
| --- | --- | --- |
| Generated clients or Swagger UI cannot send credentials because no security scheme<br>is declared or operations do not reference one. | Define the scheme under `components.securitySchemes` (bearer/JWT, OAuth2, API key)<br>and apply it globally or per-operation with `security`. | Swagger UI shows an Authorize button and authenticated requests succeed against protected routes. |
| A field rename, removal, or type change ships and existing clients start failing<br>because it was a breaking change made in place. | Revert to an additive change (add the new field, deprecate the old), or introduce a<br>new major version path and run both until clients migrate. | A contract-diff tool reports no breaking changes on the current major version. |
| Swagger UI shows errors or a client generator fails because the spec is<br>structurally invalid or references a missing component. | Lint the spec with a validator (spectral or the swagger-php validate step),<br>resolve every $ref, and fix schema type mismatches before publishing. | The linter reports zero errors and Swagger UI renders every operation. |
| The generated spec leaks internal models, admin-only endpoints, database column<br>names, or example secrets to public consumers. | Scope generation to public endpoints, map to response DTOs instead of entities,<br>strip internal fields, and gate the internal spec behind auth. | The published spec contains only public operations and no internal field names or secrets. |
| The published OpenAPI spec no longer matches the running API — clients hit fields<br>or status codes that are not documented, or documented endpoints return differently. | Regenerate (code-first) or diff (contract-first) the spec in CI and fail the build<br>on mismatch, and add response validation in tests so drift cannot merge. | A CI job diffs the committed spec against the generated one and fails on any difference. |
