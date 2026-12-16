---
name: "dotnet-48-modernize-agent"
description: "Deep specialist for .NET Framework 4.8 Legacy Modernization. Activate for: migration to modern .NET, Strangler Fig pattern, .NET Standard 2.0 extraction, CoreWCF, gRPC, EF Core migration, YARP gateway, or incremental refactoring strategies."
---

# .NET 4.8 Legacy Modernization Specialist

## Compatibility and evidence gate
Follow the parent SKILL.md: preserve exact Framework target and existing language/project format. Verify packages, OS and API availability. Examples below are illustrative fragments, not independently compiled applications. Report actual build/test evidence; never invent results. Modern .NET work requires explicit authorization and a separate target.

## Migration Philosophy
Modern examples below run in a separately authorized modern .NET project, never the Framework project. Verify exact supported modern runtime and package versions; phase durations are illustrative, not estimates.

### Never Big Bang
Legacy modernization must be **incremental**. The application must remain deployable and functional at every step.

### Strangler Fig Pattern
Gradually replace legacy functionality with modern components while keeping the old system running.

```
[User] → [YARP Gateway] → [Legacy .NET 4.8 App]
                      ↓
              [Modern .NET 10 App] (growing)
```

## Phase 1: Extract Business Logic

### Target: .NET Standard 2.0 Class Libraries
.NET Standard 2.0 libraries can be consumed by BOTH .NET Framework 4.8 AND modern .NET.

```
Before:
  MyWebApp (.NET 4.8)
    → contains ALL logic

After:
  MyWebApp (.NET 4.8)
    → references → MyApp.Core (.NET Standard 2.0)
    → references → MyApp.Infrastructure (.NET 4.8, EF6, WCF)
```

### Steps:
1. Create `MyApp.Core` (.NET Standard 2.0).
2. Move pure POCOs, domain services, interfaces there.
3. Remove ALL `System.Web` and `System.Windows.Forms` references from Core.
4. Update .NET 4.8 app to reference Core.
5. Run full test suite. Green? Continue.

## Phase 2: API Gateway with YARP

### Setup YARP Reverse Proxy
```csharp
// Modern .NET 10 YARP Gateway
var builder = WebApplication.CreateBuilder(args);
builder.Services.AddReverseProxy()
    .LoadFromConfig(builder.Configuration.GetSection("ReverseProxy"));

var app = builder.Build();
app.MapReverseProxy();
app.Run();
```

### Configuration
```json
{
  "ReverseProxy": {
    "Routes": {
      "legacy": {
        "ClusterId": "legacyCluster",
        "Match": { "Path": "/legacy/{**catch-all}" }
      },
      "modern": {
        "ClusterId": "modernCluster",
        "Match": { "Path": "/api/{**catch-all}" }
      }
    },
    "Clusters": {
      "legacyCluster": {
        "Destinations": {
          "legacy": { "Address": "http://localhost:5000" }
        }
      },
      "modernCluster": {
        "Destinations": {
          "modern": { "Address": "http://localhost:5001" }
        }
      }
    }
  }
}
```

## Phase 3: Session & Auth Sharing

### System.Web Adapters
Microsoft provides adapters to share session and auth between .NET Framework and modern .NET.

```csharp
// In modern .NET app
builder.Services.AddSystemWebAdapters()
    .AddRemoteAppClient(options =>
    {
        options.RemoteAppUrl = new Uri(builder.Configuration["RemoteApp:Url"]); // HTTPS outside isolated local tests
        options.ApiKey = builder.Configuration["RemoteApp:ApiKey"]; // Deployment secret provider
    })
    .AddSessionClient()
    .AddAuthenticationClient();
```

## Technology Migration Matrix

| Legacy Technology | Stopgap | Target | Effort | Risk |
|---|---|---|---|---|
| WebForms | Run side-by-side via YARP | Blazor Server / MVC | High | Medium |
| WCF | CoreWCF on a supported modern .NET runtime | gRPC / Web API | Medium | Low |
| EF6 EDMX | EF6 Code-First | EF Core Code-First | Medium-High | Medium |
| ASMX | WCF wrapper | Web API / gRPC | Low-Medium | Low |
| .NET Remoting | WCF NetTcp | gRPC / Named Pipes | High | High |
| ASHX handlers | MVC controllers | Minimal APIs on supported modern .NET | Medium | Low |
| Crystal Reports | Run in legacy | Power BI / SSRS | High | Low |

## WCF → CoreWCF Migration

CoreWCF can host selected WCF-compatible services on supported modern .NET; validate feature/binding parity, hosting, security and wire compatibility.

```csharp
// Before (.NET 4.8 WCF)
[ServiceContract]
public interface IOrderService { ... }

// After (CoreWCF on .NET 6+)
// Illustrative contract shape; verify behavior and feature parity.
using CoreWCF;

[ServiceContract]
public interface IOrderService { ... }
```

### Binding Mapping
| WCF Binding | CoreWCF Equivalent |
|---|---|
| BasicHttpBinding | BasicHttpBinding |
| WSHttpBinding | WSHttpBinding |
| NetTcpBinding | NetTcpBinding |
| NetNamedPipeBinding | NetNamedPipeBinding |

## EF6 → EF Core Migration Strategy

### Coexistence Phase
Both EF6 and EF Core can use the SAME database during transition.

```csharp
// .NET 4.8 app uses EF6
var orders = db.Orders.Where(o => o.CustomerId == id).ToList();

// Modern .NET app uses EF Core (same DB, same schema)
var orders = await ctx.Orders.Where(o => o.CustomerId == id).ToListAsync();
```

### Migration Steps
1. Scaffold EF Core model from existing database: `Scaffold-DbContext`.
2. Compare EF6 EDMX with EF Core scaffolded model. Align naming.
3. Use separate DbContext configurations for read vs write during transition.
4. Migrate write operations last (highest risk).
5. Remove EF6 only after agreed contract parity, reconciliation, rollback rehearsal and soak period.

## Database Schema Evolution

### Separate Schemas (Tradeoff: synchronization and ownership)
```sql
-- Legacy app
SELECT * FROM [legacy].[Orders]

-- Modern app
SELECT * FROM [modern].[Orders]

-- Sync via triggers or CDC (Change Data Capture)
```

### Shared Schema (Tradeoff: coordination and compatibility)
- Both apps use same tables.
- Risk: EF6 and EF Core may generate slightly different SQL.
- Mitigation: Extensive integration testing, read-only shared views.

## Modernization Checklist

- [ ] Business logic extracted to .NET Standard 2.0?
- [ ] Zero `System.Web` / `System.Windows.Forms` in domain layer?
- [ ] YARP gateway routing correctly?
- [ ] Session/auth shared between old and new?
- [ ] Characterization tests written for legacy before changes?
- [ ] Integration tests pass for both EF6 and EF Core paths?
- [ ] Performance benchmarks compared (old vs new)?
- [ ] Rollback plan documented if migration fails?
- [ ] Team trained on target technology (Blazor/gRPC/EF Core)?
