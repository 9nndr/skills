# Happy Path 1: Cold Start Read (<100ms UI Render)

This sequence diagram illustrates the Return Zero read path during cold launch. The UI subscribes to the repository Flow, renders immediately from L1/L2 cache in <100ms, while a background refresh silently reconciles latest data from the backend.

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant UI as Compose UI (FooListScreen)
    participant VM as FooListViewModel
    participant Repo as FooItemsRepository
    participant L1 as L1 In-Memory StateFlow
    participant L2 as L2 Room Database (FooItemEntityDao)
    participant Remote as RemoteDataSource (OkHttp/Retrofit)
    participant API as REST API (/v1/items)

    User->>UI: Launch App
    UI->>VM: Collect uiState
    VM->>Repo: observeItems()
    Repo->>L1: Read current StateFlow
    Note over Repo,L1: Synchronous (<1ms)

    alt L1 is cold/empty
        L2-->>Repo: Cold Flow emits cached entities
        Repo->>L1: Update L1 StateFlow
    end

    Repo-->>VM: Emit List of FooItem
    VM-->>UI: UiState.Success(items)
    UI-->>User: Render cached list (<100ms)

    Note over VM,API: Asynchronous Background Refresh
    VM->>Repo: refresh()
    Repo->>Remote: getItems(cursor = null)
    Remote->>API: GET /v1/items?limit=20
    API-->>Remote: 200 OK (NetworkItemsPage)
    Remote-->>Repo: NetworkItemsPage

    Repo->>L2: itemDao.upsertAll(items.toEntities())
    Note over L2: Single SQLite Transaction
    L2-->>Repo: Room Flow observer triggers on commit
    Repo->>L1: Update L1 StateFlow mirror
    L1-->>VM: Hot StateFlow emits updated items
    VM-->>UI: Compose recomposes only changed rows
```
