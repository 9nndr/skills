# Happy Path 3: Push Sync Invalidation (Return Zero Deep Dive 08)

This sequence diagram illustrates how silent FCM data-only push triggers invalidate cached client data without continuous radio polling. The push carries an event trigger rather than entity data, ensuring the REST API remains the authoritative single source of truth.

```mermaid
sequenceDiagram
    autonumber
    participant Server as Backend / DB Event
    participant FCM as Firebase Cloud Messaging (FCM)
    participant Receiver as PushSyncReceiver (FCM Service)
    participant WM as WorkManager (FooItemsRefreshWorker)
    participant Repo as FooItemsRepository
    participant Remote as RemoteDataSource (OkHttp/Retrofit)
    participant API as REST API (/v1/items)
    participant L2 as Room L2 Item Database
    participant VM as FooListViewModel
    participant UI as Compose UI (FooListScreen)

    Note over Server,FCM: External State Change (e.g. peer liked item)
    Server->>FCM: Send data-only push {"type": "items_changed"}
    FCM->>Receiver: onMessageReceived(remoteMessage)

    Note over Receiver,WM: Receiver only triggers WorkManager
    Receiver->>WM: enqueueUniqueWork("push_foo_items_refresh", KEEP)
    
    WM->>Repo: fooItemsRepository.refresh()
    Repo->>Remote: getItems(cursor = null)
    Remote->>API: GET /v1/items
    API-->>Remote: 200 OK (NetworkItemsPage)
    Remote-->>Repo: NetworkItemsPage

    Repo->>L2: itemDao.upsertAll(items.toEntities())
    Note over L2: Single SQLite Write Transaction
    L2-->>Repo: Room Flow triggers re-emission
    Repo-->>VM: StateFlow emits updated item list
    VM-->>UI: Recompose updated post rows
```
