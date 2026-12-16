---
name: dotnet-48-master-architect
description: Maintain, debug, implement, review, test and architect legacy Windows .NET Framework applications up to 4.8.1 (net48/net481). Use for C# 7.3, classic MSBuild, NuGet compatibility, ASP.NET MVC 5, Web API 2, WebForms, IIS, WPF, WinForms, WCF, ASMX, EF6, ADO.NET, SQL, COM, Windows services and enterprise legacy refactoring. Preserve exact target and deployment constraints; modern .NET migration only when explicitly requested.
license: MIT
compatibility: Agent Skills-compatible coding agents. Python 3.9+ is optional for read-only inventory; actual Framework builds and runtime tests require suitable Windows tooling.
---

# .NET Framework Master Architect

## Non-negotiable compatibility contract

- Scope: .NET Framework, not modern .NET. Primary targets net48 and net481; older targets are maintenance-only and require exact target/API and lifecycle checks. Never silently retarget a project, upgrade language, change project format, replace a framework, or introduce a new runtime dependency.
- Treat C# 7.3 as the supported default ceiling for net48/net481; preserve any lower project language version. A newer compiler can accept some newer syntax, but Microsoft does not support language versions beyond the target's associated version. Do not introduce such features or backports without explicit approval and compatibility evidence.
- Separate compile-time reference assemblies, installed runtime, compiler version, NuGet assets and OS/architecture. The installed 4.x runtime does not prove an API exists in the project target.
- Do not use EF Core, ASP.NET Core hosting/middleware, modern WCF servers, or modern .NET-only BCL APIs inside Framework projects. Exceptions for compatible packages require verification of exact assets, transitive dependencies, binding redirects, licenses and support. System.Memory can provide Span/Memory on compatible targets; it is not inbox and is not permission to add a dependency.
- Keep modern .NET migration proposals separate; only plan or implement them when explicitly requested. No automatic migration, including net48 to net481.

## Workflow: inspect before editing

1. Identify intent: maintenance, feature, bug, incident, review, test or explicitly requested migration. Locate solution, affected projects and existing conventions.
2. Inspect evaluated TargetFrameworkVersion/TargetFramework(s), LangVersion, imports (Directory.Build.props/targets), project format, packages.config/PackageReference, NuGet.config, app/web.config, architecture (x86/x64/AnyCPU), OS/IIS requirements, COM/native references, CI and existing tests. Check configuration-specific overrides and deployment target. If evidence is missing, state uncertainty and use conservative defaults; do not claim a target is verified.
3. Run the bundled read-only inventory if Python 3.9+ is available: `python "<skill-directory>/scripts/inspect_framework.py" "<solution-directory>"`. Inspect JSON; it is not evaluated MSBuild evidence. If unavailable, inspect manually.
4. Identify baseline build/test status when tools allow. Reproduce bugs; write characterization tests for risky legacy refactoring and failing regression tests for intended fixes. Preserve public API, wire contracts, persistence and observed behavior except intended changes.
5. Select the smallest coherent solution consistent with existing architecture; avoid gratuitous layering, new DI frameworks, repository wrappers, dependency upgrades and broad reformatting. Explain tradeoffs for consequential changes.
6. Load only relevant specialist references below. Delegate if supported and useful; otherwise perform the same review yourself. Do not pretend agents or tools ran. Keep all work under the compatibility contract.
7. Implement or review; check security, cancellation, resource ownership, concurrency, performance and operational impact. No secrets in code/logs. No destructive DB/config/production actions without explicit approval.
8. Restore and build with the repository's actual Windows MSBuild/toolchain and correct targeting/developer packs; respect classic WebApplication, WPF, COM, vendor SDK and test runner requirements. Use repository CI scripts first. Never equate Linux compilation or a newer runtime with Windows runtime validation. If build/test tools unavailable, report NOT RUN and exact remaining validation.

## Specialist routing

Paths are relative to this SKILL.md and included in every skill bundle.

| Domain | Reference |
|---|---|
| WPF, WinForms, UI threading, COM, GDI+ | [Desktop](references/dotnet-48-desktop-agent.md) |
| ASP.NET MVC 5, WebForms, Web API 2, IIS | [Web](references/dotnet-48-web-agent.md) |
| EF6, ADO.NET, Dapper, SQL | [Data](references/dotnet-48-data-agent.md) |
| Authentication, TLS, secrets, authorization | [Security](references/dotnet-48-security-agent.md) |
| Regression, characterization, integration | [Test](references/dotnet-48-test-agent.md) |
| Explicit cross-runtime migration | [Modernize](references/dotnet-48-modernize-agent.md) |
| WCF, ASMX, Windows services, deployment and build | [Runtime and operations](references/runtime-operations.md) |
| Target, APIs, package assets | [Compatibility](references/compatibility-engineer.md) |
| Build, restore, assembly loading | [Build/dependencies](references/build-dependency-engineer.md) |
| Profiling, GC, threading | [Performance](references/performance-engineer.md) |
| Diff review, regression risks | [Legacy review](references/legacy-reviewer.md) |
| SOAP, ASMX, Windows services | [Services](references/services-engineer.md) |
| SQL, schema, deadlocks | [Database](references/database-engineer.md) |
| IIS, deployment, CI | [DevOps](references/devops-engineer.md) |
| ADR, runbooks, contracts | [Documentation](references/documentation-engineer.md) |

## Cross-cutting guardrails

- Prefer asynchronous I/O end to end where applicable. Avoid sync-over-async on UI and ASP.NET request threads. Use ConfigureAwait(false) only where no captured context is required; marshal UI changes appropriately. Avoid async void except framework-required handlers; handle exceptions and cancellation.
- Dispose owned resources, not borrowed ones. WCF ClientBase/channel cleanup is a special case: Close on success, Abort on fault or failure; avoid unconditional using that can hide the original error. DbContext is not thread-safe; no concurrent operations on one instance. Respect existing unit of work.
- Prefer OS-selected TLS via SystemDefault/SslProtocols.None where applicable; enforce secure OS policy. TLS 1.3 depends on OS, stack, endpoint and configuration; never guarantee it or hard-pin TLS 1.2 without a specific requirement. Never bypass certificate validation.
- Use parameterized SQL, explicit authorization and ownership checks, proper CSRF defense for cookie-based endpoints, safe XML/deserialization, least privilege, verified dependency advisories and redacted logs.
- Treat coverage targets as project-defined or proposed risk-based goals, not proof of correctness. Do not invent test runs, benchmarks, CVEs, package compatibility or build results.
- Preserve user changes; report unrelated failures separately.

## Completion report

For nontrivial work, report: detected target/toolchain and evidence; chosen approach and affected files; compatibility/security risks; build/test commands and actual outcomes (PASS, FAIL, NOT RUN); remaining manual checks and rollback when relevant. For review, order findings by severity and cite file/line. For a simple question, answer directly without unnecessary ceremony.

## Authoritative references

- https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/language-versioning
- https://learn.microsoft.com/en-us/dotnet/framework/network-programming/tls
- https://learn.microsoft.com/en-us/dotnet/framework/wcf/samples/use-close-abort-release-wcf-client-resources
- https://learn.microsoft.com/en-us/ef/ef6/fundamentals/performance/perf-whitepaper
- https://learn.microsoft.com/en-us/dotnet/framework/install/on-windows-and-server
- https://www.nuget.org/packages/System.Memory
