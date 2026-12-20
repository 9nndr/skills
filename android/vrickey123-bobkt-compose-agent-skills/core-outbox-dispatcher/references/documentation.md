# OutboxDispatcher (Network / Infrastructure)

The `OutboxDispatcher` orchestrates asynchronous synchronization of local mutations to backend wire surfaces. It provides a lightweight `kick()` entrypoint that enqueues guaranteed, durable background drain tasks via Android `WorkManager`.

---

## Component Overview

| Attribute | Specification |
| :--- | :--- |
| **Layer & Scope** | Infrastructure & Sync (`:core:outbox-dispatcher`) |
| **Primary API** | `OutboxDispatcher`, `SyncWorker`, `PushSyncReceiver` |
| **Key Collaborators** | `WorkManager`, `OutboxActionDao`, `RemoteDataSource`, `FooItemsRepository` |

---

## Public API

| Function / Component | Parameters | Return Type | Concurrency / Dispatcher | Description |
| :--- | :--- | :--- | :--- | :--- |
| `kick()` (`OutboxDispatcher`) | None | `Unit` | Non-blocking | Enqueues a unique `OneTimeWorkRequest` with `ExistingWorkPolicy.KEEP` to coalesce bursts and drain pending outbox rows. |
| `doWork()` (`SyncWorker`) | None | `Result` | `Dispatchers.IO` (`CoroutineWorker`) | Reads pending FIFO rows from `OutboxActionDao`, POSTs to `/v1/items/{id}/actions`, and deletes acknowledged rows on 2xx. |
| `onMessageReceived()` (`PushSyncReceiver`) | `remoteMessage: RemoteMessage` | `Unit` | Background Thread | Receives silent data-only FCM push triggers and schedules `FooItemsRefreshWorker`. |

---

## Data Models & Schema

### Background Synchronization Constraints (`Worker Schema`)
*Deterministic work configuration parameters enforcing network requirements and backoff policies.*

| Work Parameter | Setting | Specification | Purpose |
| :--- | :--- | :--- | :--- |
| **Network Type** | `NetworkType.CONNECTED` | Required | Worker execution pauses when device loses network connectivity. |
| **Unique Work Policy** | `ExistingWorkPolicy.KEEP` | Coalescing | Multiple successive `kick()` calls collapse into a single active/pending work request. |
| **Backoff Policy** | `BackoffPolicy.EXPONENTIAL` | 30 Seconds | Exponential backoff delay prevents hammering backends during 5xx server downtime. |

---

## Code Example

```kotlin
class OutboxDispatcher @Inject constructor(
    @ApplicationContext private val context: Context
) {
    fun kick() {
        val constraints = Constraints.Builder()
            .setRequiredNetworkType(NetworkType.CONNECTED)
            .build()

        val work = OneTimeWorkRequestBuilder<SyncWorker>()
            .setConstraints(constraints)
            .setBackoffCriteria(BackoffPolicy.EXPONENTIAL, 30, TimeUnit.SECONDS)
            .build()

        WorkManager.getInstance(context)
            .enqueueUniqueWork("sync_outbox_drain", ExistingWorkPolicy.KEEP, work)
    }
}
```

---

## Architectural Rules & Guardrails

### 1. Process Durability
The outbox row exists in the Room database before the network socket opens, meaning mutations outlive application crashes and device restarts.

### 2. Burst Coalescing (`ExistingWorkPolicy.KEEP`)
Rapid successive taps (e.g. toggling like repeatedly) invoke `kick()` multiple times, but `ExistingWorkPolicy.KEEP` collapses these redundant requests into a single background drain pass.

### 3. Idempotent Deduplication
Because the client generates a UUID `actionId` prior to database insertion, `SyncWorker` safely retries requests over unstable networks without risk of the server double-applying actions.

### 4. Push Invalidation vs Periodic Sync (Return Zero Deep Dive 08)
When state updates on the server, polling on an interval is an anti-pattern (it keeps cellular radios active and wastes battery). Instead, the server emits a **silent, data-only FCM push trigger**:
- **Push as Trigger, Not Data**: The push carries only an event trigger (`{"type": "items_changed"}`), not raw entity data.
- **Delegation to WorkManager**: The receiver enqueues `FooItemsRefreshWorker`, which calls `fooItemsRepository.refresh()`.

---

## Anti-Patterns & Pitfalls

| Anti-Pattern | Why It Fails | Canonical Remediation |
| :--- | :--- | :--- |
| **Background Polling Loops** | Running periodic `while(true) { delay(30_000) }` drains battery by preventing cellular radios from sleeping. | Use silent FCM push triggers to wake device only when state changes. |
| **Carrying State in Push Payloads** | Parsing partial items from push creates competing write paths to Room and risks cache desynchronization. | Treat push as an invalidation trigger; fetch authoritative state via REST API. |
| **Executing Network Calls in Receivers** | Doing network I/O directly in `BroadcastReceiver` triggers ANRs and OS process termination. | Always delegate background work to `WorkManager`. |

## Implementation Patterns & Templates
- [OutboxDispatcherTemplate.md](../assets/OutboxDispatcherTemplate.md)
- [SyncWorkerTemplate.md](../assets/SyncWorkerTemplate.md)
- [PushSyncHandlerTemplate.md](../assets/PushSyncHandlerTemplate.md)

## References
- [documentation.md](../../core-database-outbox-dao/references/documentation.md)
- [documentation.md](../../data-model/references/documentation.md)

## Documentation Web Links
- https://returnzero.dev/study/mobile/design/android-app-template#model-and-api
- https://returnzero.dev/study/mobile/design/android-app-template#dd3
- https://returnzero.dev/study/mobile/design/android-app-template#dd8
- https://returnzero.dev/study/mobile/concepts/background-work-and-scheduling#one-time-vs-periodic

## Dependencies
- `androidx.work:work-runtime-ktx`
- `androidx.hilt:hilt-work`
- `com.google.firebase:firebase-messaging-ktx`