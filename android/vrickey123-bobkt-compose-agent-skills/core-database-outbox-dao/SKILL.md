---
name: core-database-outbox-dao
description: Durable Room SQLite Outbox table (outbox_actions) and DAO for offline-first optimistic writes and FIFO sync reconciliation.
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-09-15'
  keywords:
  - Outbox DAO
  - Offline-First Writes
  - Durable Outbox
  - Room Database
  - Optimistic UI
---

# Local Storage: Room Outbox DAO & Queue

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| `OutboxActionEntity` | Durable Room SQLite table (`outbox_actions`) storing pending mutations. |
| `OutboxActionDao` | DAO interface providing FIFO queries, status transitions, and row purging. |
| FIFO Draining Order | Draining pending mutations by ascending `createdAt` timestamp. |
| Client UUID Idempotency | Client-minted RFC 4122 v4 UUID preventing double-application on server. |

## Core Rules & Guardrails
1. **Client-Minted UUID Idempotency**: Each mutation generates a random UUID key matching the HTTP request.
2. **Strict FIFO Ordering**: Always drain with `WHERE state = 'PENDING' ORDER BY createdAt ASC`.
3. **Atomic Transactional Pairing**: Local database update and outbox insertion must share one `db.withTransaction`.
4. **Purge on ACK**: Remove or mark completed outbox rows immediately upon 2xx server response.

## Code Templates & Assets
- [OutboxActionDaoTemplate.md](assets/OutboxActionDaoTemplate.md): Room DAO for outbox mutations and FIFO queries.

## References
- [Outbox DAO Documentation](references/documentation.md)
- [Return Zero Deep Dive 03: Optimistic Write Seam](https://returnzero.dev/study/mobile/design/android-app-template#dd3)

## Trigger Phrases
- "OutboxActionDao", "outbox_actions", "durable outbox"
- "offline-first writes", "optimistic mutation SQLite", "FIFO outbox"
