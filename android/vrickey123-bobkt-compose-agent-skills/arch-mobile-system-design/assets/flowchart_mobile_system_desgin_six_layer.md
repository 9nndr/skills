```mermaid
flowchart TD
    %% UI Layer
    subgraph UI ["UI | Screens & ViewModels"]
        LS["FooList\nScreen"] --> LVM["FooListViewModel\nStateFlow#60;FooUiState#62;"]
        DS["FooDetail\nScreen"] --> DVM["FooDetailViewModel\nStateFlow#60;FooDetailUiState#62;"]
    end

    %% Domain Layer
    subgraph Domain ["Domain | UseCases"]
        PA["PerformFooAction \nFlow#60;FooItem#62;"]
        OI["GetFooItems \nFlow#60;List#60;FooItem#62;#62;"]
        GID["GetFooItemDetail \nFlow#60;FooItemDetail#62;"]
    end

    %% Data Layer
    subgraph Data ["Data | Repositories"]
        direction LR
        IR["FooItemsRepository"] --> CIL["Coil\nImageLoader"]
    end

    %% Local Storage Layer
    subgraph LocalStorage ["Local Storage | Persistent DB & In-Memory Cache"]
        RO["Room\noutbox"]
        RI["Room FooItems (L2) \nFlow#60;List#60;FooItem#62;#62;"]
        L1["L1 InMemory\nStateFlow#60;List#60;FooItem#62;#62;"]
        DC["Image Cache\n(Coil LRU & Disk)"]
    end

    %% Network Layer
    subgraph Network ["Network | Push | Sensors"]
        OD["OutboxDispatcher\n(WorkManager)"]
        RDS["RemoteDataSource\n(OkHttp + Retrofit)"]
    end

    %% Backend Layer
    subgraph Backend ["Backend"]
        API["REST API"]
        CDN["Image CDN"]
    end

    %% Connections: UI -> Domain
    LVM --> PA
    LVM --> OI
    DVM --> GID

    %% Connections: Domain -> Data
    PA --> IR
    OI --> IR
    GID --> IR

    %% Connections: FooItemsRepository -> Local Storage & Network
    IR --> RO
    IR --> RI
    IR --> L1
    IR --> RDS

    %% Connections: Room Outbox & OutboxDispatcher
    OD --> API
    OD --> IR

    %% Connections: RemoteDataSource
    RDS --> API
    RDS --> RI

    %% Connections: Coil ImageLoader -> Caching & CDN
    CIL --> DC
    CIL --> CDN

    style UI fill:#EBF0F8
    style Domain fill:#DDE5F5
    style Data fill:#DDE5F0
    style LocalStorage fill:#E6F3E9
    style Network fill:#FCE7E7
    style Backend fill:#F2F2F2
```