```mermaid
sequenceDiagram
    autonumber
    actor User
    participant UI as Compose UI / Screen
    participant VM as ViewModel (StateFlow)
    participant Obs as NetworkObserver
    participant Repo as Repository (safeNetworkCall)
    participant Net as OkHttp RetryInterceptor
    participant API as Backend REST API

    Note over UI,API: Scenario 1: Transient Infrastructure Failure (5xx / Timeout)
    VM->>Repo: refresh()
    Repo->>Net: GET /v1/items
    Net->>API: HTTP Request
    API-->>Net: 503 Service Unavailable
    Note over Net: Calculate exponential backoff plus jitter
    Net->>API: Retry 1 (with backoff)
    API-->>Net: 200 OK (Recovered)
    Net-->>Repo: 200 OK (Transient failure absorbed)
    Repo-->>VM: Result.Success(Unit) & Room emits updated items

    Note over UI,API: Scenario 2: Permanent Domain Failure (4xx Client Error)
    VM->>Repo: login(email, password)
    Repo->>Net: POST /v1/auth/login
    Net->>API: HTTP Request
    API-->>Net: 401 Unauthorized
    Note over Net: 4xx is permanent - DO NOT RETRY
    Net-->>Repo: 401 Response
    Note over Repo: safeNetworkCall maps 401 to DataError.Network.UNAUTHORIZED
    Repo-->>VM: Result.Error(DataError.Network.UNAUTHORIZED)
    VM-->>UI: UiState(errorMessageRes = error.toStringRes())

    Note over UI,API: Scenario 3: Device Connectivity Loss (Session State)
    Note over Obs: ConnectivityManager detects offline
    Obs-->>VM: emits isOnline = false
    VM-->>UI: isOffline = true
    UI-->>User: Renders non-blocking offline banner and reads cached L2 data
```
