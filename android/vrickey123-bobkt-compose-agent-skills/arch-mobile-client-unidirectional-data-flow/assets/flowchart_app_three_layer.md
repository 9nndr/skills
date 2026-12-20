```mermaid
flowchart TD
    %% UI Layer
    subgraph UI ["UI • Compose + ViewModel"]
        Screen(["@Composable Screen • renders UiState"])
        VM(["ViewModel • StateFlow<UiState>"])
    end

    %% Domain Layer
    subgraph Domain ["Domain • use case"]
        UC(["UseCase • Flow<T> / suspend"])
    end

    %% Data Layer
    subgraph Data ["Data • repository"]
        Repo(["Repository • Flow<T>"])
    end

    %% Downward Flow (Events/Requests)
    Screen -->|Events| VM
    VM -->|Execute| UC
    UC -->|Fetch/Update| Repo

    %% Upward Flow (State/Data Streams)
    Repo -->|Data| UC
    UC -->|Result| VM
    VM -->|State| Screen

    style UI fill:#EBF0F8
    style Domain fill:#DDE5F5
    style Data fill:#DDE5F0
```