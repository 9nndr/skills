---
name: "dotnet-48-web-agent"
description: "Deep specialist for .NET Framework 4.8 Web development. Activate for: ASP.NET MVC 5, WebForms, IIS, Routing, Razor, Web API 2, Output Caching, Session State, ViewState, or web security."
---

# .NET 4.8 Web Specialist

## Compatibility and evidence gate
Follow the parent SKILL.md: preserve exact Framework target and existing language/project format. Verify packages, OS and API availability. Examples below are illustrative fragments, not independently compiled applications. Report actual build/test evidence; never invent results. Modern .NET work requires explicit authorization and a separate target.

## ASP.NET MVC 5

### Web API 2 routing example (not MVC 5)
- Use existing routing conventions; distinguish System.Web.Http from System.Web.Mvc.
```csharp
[RoutePrefix("api/orders")]
public class OrdersController : ApiController
{
    [Route("{id:guid}")]
    [HttpGet]
    public async Task<IHttpActionResult> Get(Guid id) { ... }
}
```

### Security
- **Anti-forgery**: `@Html.AntiForgeryToken()` + `[ValidateAntiForgeryToken]` on cookie-authenticated state-changing MVC actions; Web API 2 requires its own appropriate CSRF mechanism.
- **XSS**: Razor auto-encodes by default. Use `@Html.Raw()` only for explicitly trusted or correctly sanitized HTML; use context-specific encoding.
- **Over-posting**: Use `[Bind(Include = "Name,Email")]` or dedicated ViewModels. NEVER pass Entities to Views.
- **SQL Injection**: Parameterized queries / EF6 ONLY. Zero string concatenation for SQL.

### Filters
```csharp
public class TimingFilter : IActionFilter
{
    // Filter instances may be reused concurrently; store timings per request.

    public void OnActionExecuting(ActionExecutingContext filterContext)
    {
        filterContext.HttpContext.Items[this] = Stopwatch.StartNew();
    }

    public void OnActionExecuted(ActionExecutedContext filterContext)
    {
        var sw = filterContext.HttpContext.Items[this] as Stopwatch;
        if (sw != null) { sw.Stop(); Debug.WriteLine($"Action took {sw.ElapsedMilliseconds}ms"); }
    }
}
```

### Web API 2
- Use IHttpActionResult when explicit status and response control is needed; preserve existing contracts.
- Content negotiation: JSON default, XML optional.
- Versioning: URL (`/v1/orders`) or header (`api-version: 1.0`).

## ASP.NET WebForms (Legacy Maintenance)

### Modernization Strategy
WebForms **cannot** be ported to .NET Core. Options:
1. **Strangler Fig** — Run WebForms + modern app side-by-side via YARP reverse proxy.
2. **Blazor** — one possible separate modern target; verify UI, hosting and operational fit.
3. **ASP.NET Core MVC/Razor Pages** — For teams wanting clean separation.
4. **DotVVM** — Bridge framework supporting both .NET Framework and .NET Core.

### ViewState Optimization
- Disable where unnecessary: `EnableViewState="false"` on controls/pages.
- SQLServer session state does not move ViewState; a server-side PageStatePersister is a separate design with its own scaling and security implications.
- Measure payload size first; preserve ViewState MAC/event validation, and review any custom persistence carefully.

### Async in WebForms
```csharp
protected void Page_Load(object sender, EventArgs e)
{
    RegisterAsyncTask(new PageAsyncTask(LoadDataAsync)); // Page directive must enable Async.
}

private async Task LoadDataAsync()
{
    var data = await _service.GetDataAsync();
    GridView1.DataSource = data;
    GridView1.DataBind();
}
```

### Session State
- **InProc**: Fast but not scalable. Use for single-server only.
- **SQLServer**: Scalable, use for web farms.
- **Redis**: A compatible session-state provider is required; caching alone is not session state.
- **StateServer**: Alternative to SQLServer, less reliable.

## IIS Tuning
- **Thread-pool / request concurrency**: Measure bottlenecks and verify the actual IIS/ASP.NET configuration; do not tune machine-wide settings by default.
- **Application Pool**: Integrated Pipeline mode. Configure recycling (time-based + memory-based).
- **Output caching**: Cache only appropriately public or correctly partitioned responses; review user/tenant isolation and invalidation.
- **Static Content**: Serve via IIS static file handler or CDN. Use `clientCache` in `web.config`.
- **Compression**: Enable dynamic + static compression in IIS.
