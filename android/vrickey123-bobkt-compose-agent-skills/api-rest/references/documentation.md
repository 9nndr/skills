# REST API (Wire)

The REST API defines the authoritative remote wire contracts for feed retrieval, detail viewing, and optimistic action synchronization. It enforces opaque cursor pagination, Bearer authentication, and client-minted UUID idempotency.

---

## Component Overview

| Attribute | Specification |
| :--- | :--- |
| **Layer & Scope** | Backend & Remote Wire (`/v1/*`, `:core:network`) |
| **Primary API** | `GET /v1/items`, `GET /v1/items/{id}`, `POST /v1/items/{id}/actions` |
| **Key Collaborators** | `RemoteDataSource`, `RetrofitAppApi`, `SyncWorker` |

---

## Public API

| HTTP Method & Path | Query / Path Parameters | Headers | Request Body | Response Body | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `GET /v1/items` | `cursor: String?`, `limit: Int = 20` | `Authorization: Bearer <token>` | None | `NetworkItemsPage` | Fetches feed page using server-minted opaque cursor token. |
| `GET /v1/items/{itemId}` | `itemId: String` (Path) | `Authorization: Bearer <token>` | None | `NetworkItem` | Retrieves authoritative detail entity for specified item ID. |
| `POST /v1/items/{itemId}/actions` | `itemId: String` (Path) | `Authorization: Bearer <token>`, `Idempotency-Key: <uuid>` | `NetworkOutboxActionRequest` | `NetworkOutboxActionResponse` | Executes idempotent user mutation; returns updated item state. |

---

## Data Models & Schema

### `NetworkItemsPage` (`Wire Model`)
*JSON schema returned by `GET /v1/items`.*

| Field | JSON / Kotlin Type | Required / Nullable | Description |
| :--- | :--- | :--- | :--- |
| `items` | `Array<NetworkItem>` | Required | Array of wire item models. |
| `nextCursor` | `String?` | Nullable | Opaque token for subsequent page; null when end of feed is reached. |

### `NetworkItem` (`Wire Model`)
*JSON schema representing individual item on wire.*

| Field | JSON / Kotlin Type | Required / Nullable | Description |
| :--- | :--- | :--- | :--- |
| `id` | `String` | Required | Unique server-assigned entity ID. |
| `authorId` | `String` | Required | Author user ID. |
| `createdAt` | `String` (ISO 8601) | Required | Creation timestamp. |
| `title` | `String` | Required | Item title or headline. |
| `likeCount` | `Long` | Required | Server-calculated total like count. |
| `commentCount` | `Long` | Required | Server-calculated total comment count. |
| `imageUrl` | `String?` | Nullable | CDN asset URL. |
| `imageAspectRatio` | `Float?` | Nullable | Pre-computed aspect ratio. |

### `NetworkOutboxActionRequest` (`Wire Model`)
*JSON payload sent to `POST /v1/items/{itemId}/actions`.*

| Field | JSON / Kotlin Type | Required / Nullable | Description |
| :--- | :--- | :--- | :--- |
| `actionId` | `String` | Required | Client-generated UUID idempotency key matching the HTTP header. |
| `kind` | `String` | Required | Action discriminator string (`LIKE`, `UNLIKE`, `COMMENT`). |
| `payload` | `String?` | Nullable | Optional action body payload. |

---

## Architectural Rules & Guardrails

### 1. Opaque Cursor Pagination
The client treats `nextCursor` as an opaque token, passing it back on subsequent requests without parsing. This allows the backend to alter pagination strategies (ID-based, timestamp-based, keyset, or HMAC-signed) without breaking mobile clients.

### 2. Client-Generated UUID Idempotency
Clients generate a UUID before writing to the outbox table. On every network retry, the identical `actionId` is transmitted in both the body and `Idempotency-Key` header. The backend deduplicates requests, ensuring a mutation is committed exactly once.

### 3. Bearer Token Authentication
Every request includes an `Authorization: Bearer <token>` header. The server derives viewer identity directly from the authenticated JWT/token.

---

## Anti-Patterns & Pitfalls

| Anti-Pattern | Why It Fails | Canonical Remediation |
| :--- | :--- | :--- |
| **Offset-Based Pagination (`offset=20&limit=20`)** | When new items are inserted at the feed head, offsets slide, causing duplicate and skipped rows. | Use opaque cursor pagination (`cursor=<token>`). |
| **Missing Idempotency Key** | Transient network disconnects during POST requests cause double-likes or duplicate comments. | Generate UUID client-side and pass as `Idempotency-Key`. |
| **Parsing Cursor on Client** | Violates server abstraction and breaks when cursor encoding schemes update. | Treat cursors strictly as opaque Strings. |

---

## Implementation Patterns & Templates
- [openapi_spec.yaml](../assets/openapi_spec.yaml)
- [curl_examples.sh](../assets/curl_examples.sh)
- [mock_items_page.json](../assets/mock_items_page.json)

---

## References
- [documentation.md](../../core-network/references/documentation.md)
- [documentation.md](../../data-repository/references/documentation.md)
- [documentation.md](../../core-outbox-dispatcher/references/documentation.md)

---

## Documentation Web Links
- https://returnzero.dev/study/mobile/design/android-app-template#model-and-api
- https://returnzero.dev/study/mobile/design/android-app-template#dd5
- https://returnzero.dev/study/mobile/concepts/offline-first-and-sync#idempotency-keys