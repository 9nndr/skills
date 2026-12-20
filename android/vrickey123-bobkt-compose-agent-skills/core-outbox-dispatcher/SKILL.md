---
name: core-outbox-dispatcher
description: Background draining of queued Room outbox mutations using Android WorkManager and FCM silent push invalidation triggers in :core:outbox.
license: Apache-2.0
metadata:
  author: vrickey123
  last-updated: '2026-09-15'
  keywords:
  - WorkManager
  - SyncWorker
  - Outbox Dispatcher
  - Background Sync
  - Push Invalidation
---

# Network: Outbox Background Sync & Push Invalidation

## Key Concepts

| Class / Concept | Purpose & Responsibility |
| :--- | :--- |
| `OutboxDispatcher` | Component triggering background synchronization via `kick()` and WorkManager. |
| `SyncWorker` | Hilt-injected `CoroutineWorker` draining pending outbox rows in FIFO order. |
| Burst Coalescing | Collapsing rapid mutation triggers into a single worker via `ExistingWorkPolicy.KEEP`. |
| Push Invalidation | Silent FCM data pushes waking the device to trigger cache invalidation and refresh. |

## Core Rules & Guardrails
1. **Burst Coalescing**: Use `ExistingWorkPolicy.KEEP` so rapid clicks share a single worker execution.
2. **Network Constraints**: Require `NetworkType.CONNECTED` before launching background network drains.
3. **Push as Trigger**: Silent pushes signal invalidation only; data is always fetched from the authoritative REST API.
4. **Purge on ACK Only**: Delete outbox records only after confirmed 2xx server receipt.
5. **Worker Testing Strategy Selection**:
   - Use **`SyncWorkerRobolectricTestTemplate.md`** (WorkManager Test Harness) when verifying WorkManager constraints or `TestListenableWorkerBuilder` integration with Robolectric.
   - Use **`SyncWorkerFakeTestTemplate.md`** (Pure Kotlin Fake Test) when performing fast (<10ms) zero-overhead unit testing on the host JVM.

## Code Templates & Assets
- [OutboxDispatcherTemplate.md](assets/OutboxDispatcherTemplate.md): WorkManager enqueue orchestrator.
- [SyncWorkerTemplate.md](assets/SyncWorkerTemplate.md): CoroutineWorker draining outbox rows.
- [SyncWorkerRobolectricTestTemplate.md](../arch-testing-strategies/assets/SyncWorkerRobolectricTestTemplate.md): Robolectric WorkManager harness test template for @HiltWorker execution.
- [SyncWorkerFakeTestTemplate.md](../arch-testing-strategies/assets/SyncWorkerFakeTestTemplate.md): Pure Kotlin fake test template for fast outbox action draining verification.
- [PushSyncHandlerTemplate.md](assets/PushSyncHandlerTemplate.md): Silent FCM push receiver waking cache invalidation.

## References
- [Outbox Dispatcher Documentation](references/documentation.md)
- [Return Zero Deep Dive 03: Outbox Draining](https://returnzero.dev/study/mobile/design/android-app-template#dd3)
- [Return Zero Deep Dive 08: Push Invalidation](https://returnzero.dev/study/mobile/design/android-app-template#dd8)

## Trigger Phrases
- "OutboxDispatcher", "SyncWorker", "WorkManager outbox"
- "silent push sync", "PushSyncReceiver", "background outbox drain"
