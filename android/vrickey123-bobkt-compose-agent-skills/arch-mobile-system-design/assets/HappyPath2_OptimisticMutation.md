# Happy Path 2: Optimistic Mutation (<16ms Tap-to-Render)

This sequence diagram illustrates the Return Zero optimistic write path (Deep Dive 03). A user interaction immediately mutates local L2 cache and enqueues a durable OutboxAction within an atomic SQLite transaction. Background draining occurs asynchronously without blocking the main UI thread.

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant UI as Compose UI (FooListScreen)
    participant VM as FooListViewModel
    participant UseCase as PerformFooActionUseCase
    participant Repo as FooItemsRepository
    participant DB as Room SQLite (FooItemEntityDao + OutboxActionDao)
    participant Disp as OutboxDispatcher (WorkManager)
    participant Worker as SyncWorker (CoroutineWorker)
    participant API as REST API (/v1/items/{id}/actions)

    User->>UI: Tap "Like" button
    UI->>VM: onLikeClick(itemId)
    VM->>UseCase: invoke(itemId, LIKE)
    UseCase->>Repo: performAction(itemId, LIKE)

    Note over Repo,DB: Phase 1: Atomic Local Commit (<16ms)
    rect rgb(240, 248, 255)
        Repo->>DB: db.withTransaction
        Repo->>DB: itemDao.toggleLike(itemId, liked = true)
        Repo->>DB: outboxActionDao.insert(OutboxActionEntity(PENDING))
        DB-->>Repo: Commit transaction
    end

    DB-->>Repo: Room Flow triggers re-emission
    Repo-->>VM: Hot StateFlow emits updated item (liked = true)
    VM-->>UI: Recompose Like icon & increment counter (<16ms)
    UI-->>User: Immediate visual confirmation

    Note over Repo,API: Phase 2: Asynchronous Background Drain
    Repo->>Disp: kick()
    Disp->>Worker: Enqueue OneTimeWork (ExistingWorkPolicy.KEEP)
    
    Worker->>DB: outboxActionDao.all()
    DB-->>Worker: List of OutboxActionEntity

    loop For each pending action
        Worker->>API: POST /v1/items/{id}/actions (Header: Idempotency-Key)
        alt 2xx Authoritative ACK
            API-->>Worker: 200 OK (NetworkOutboxActionResponse)
            Worker->>DB: outboxActionDao.deleteByOpIds(listOf(actionId))
            Worker->>DB: itemDao.upsert(response.item.toEntity())
        else Transient 5xx / Network Timeout
            API-->>Worker: Error / Timeout
            Note over Worker: Worker halts loop; retries with exponential backoff
        end
    end
```
