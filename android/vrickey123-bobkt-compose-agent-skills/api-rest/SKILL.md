---
name: api-rest
description: RESTful API contracts adhering to Return Zero standards with opaque cursor pagination, client-minted UUID idempotency, and Bearer auth.
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-09-15'
  keywords:
  - REST API
  - Cursor Pagination
  - Idempotency Key
  - Bearer Auth
  - Wire Contracts
---

# API: RESTful Contract Design & Consumption

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| `GET /v1/items` | Feed endpoint returning items page with opaque `nextCursor` token. |
| `POST /v1/items/{id}/actions` | Mutation endpoint requiring client-generated UUID `Idempotency-Key` header. |
| Opaque Cursor | Non-positional cursor token preventing off-by-one pagination bugs across mutations. |
| Three-Model Layout | Separation of JSON wire models (`NetworkItem`) from Room entities and Domain. |

## Core Rules & Guardrails
1. **Opaque-Cursor Pagination Only**: Never use positional `offset`/`limit`; paginate solely via server-minted cursor tokens.
2. **Idempotency Keys on Mutations**: All mutation POST requests must include client-minted `Idempotency-Key: <uuid>`.
3. **Three-Model Layout Discipline**: Wire DTOs (`Network*`) must never contain Room annotations or domain business logic.
4. **Standard Auth Headers**: Authenticated requests must supply `Authorization: Bearer <token>`.

## Code Templates & Assets
- [openapi_spec.yaml](assets/openapi_spec.yaml): Authoritative OpenAPI 3.0 contract specification.
- [mock_items_page.json](assets/mock_items_page.json): Sample REST payload with cursor envelope.
- [curl_examples.sh](assets/curl_examples.sh): Command-line HTTP request verification scripts.

## References
- [REST API Reference Documentation](references/documentation.md)
- [Return Zero Model and API Guide](https://returnzero.dev/study/mobile/design/android-app-template#model-and-api)

## Trigger Phrases
- "REST API", "cursor pagination", "nextCursor"
- "Idempotency-Key", "OpenAPI spec", "HTTP wire contract"
