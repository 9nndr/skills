```mermaid
flowchart TD
    Presentation["<b>Presentation</b><br/>ViewModels, UI, UiState"]
    Data["<b>Data</b><br/>Repository implementations, Room, Retrofit, WorkManager"]
    Domain["<b>Domain</b><br/>Use cases, repository interfaces, pure Kotlin models"]
    CoreCommon["<b>Core / Common</b><br/>DI, DB setup, network setup, utils"]

    Presentation --> Domain
    Data --> Domain
    Domain --> CoreCommon

    style Presentation fill:#EDE7F6,stroke:#5E35B1,stroke-width:2px,color:#1A237E
    style Data fill:#E3F2FD,stroke:#1E88E5,stroke-width:2px,color:#0D47A1
    style Domain fill:#E8F5E9,stroke:#43A047,stroke-width:2px,color:#1B5E20
    style CoreCommon fill:#FFF8E1,stroke:#FB8C00,stroke-width:2px,color:#E65100
```
