# Runtime, services, build and deployment

Apply the parent compatibility contract. Inspect rather than assume.

## Build and dependencies
- Classic projects use TargetFrameworkVersion (for example v4.8), SDK-style use TargetFramework (net48/net481). Inspect imports and configuration/platform overrides. Do not convert between formats implicitly.
- Use existing build scripts. On Windows, locate Visual Studio MSBuild and relevant workloads/targeting packs; restore packages.config via NuGet or MSBuild RestorePackagesConfig when supported, and PackageReference with MSBuild restore. Example only: MSBuild.exe My.sln /t:Restore /p:RestorePackagesConfig=true then MSBuild.exe My.sln /p:Configuration=Release. Use the solution's actual platform and runner; validate resolved reference paths.
- Inspect NU/MSB errors, assembly versions, strong names, binding redirects, GAC, COM registration, x86/x64 native DLLs and vendor constraints. For assembly load failures capture exact exception, architecture and probing evidence; use Fusion logs only in a controlled diagnostic environment and disable afterwards.
- Check exact NuGet version and resolved assets; netstandard2.0 can be compatible, netstandard2.1 is not supported by .NET Framework. Do not assume the latest package version works.

## WCF / ASMX
- Preserve SOAP action, namespace, serialization, data contracts, fault contracts, binding/security mode, quotas and timeouts. Identify host (IIS/WAS/self-host/Windows Service) and client generation approach.
- Close owned healthy channels/clients on success; Abort on failure/fault, preserving original exceptions. Do not retry non-idempotent operations automatically. Test actual endpoint interoperability.
- Use bounded message sizes and timeouts, validate certificates, avoid anonymous endpoints unless intentional. ASMX remains System.Web technology; do not silently replace it.

## Windows services / deployment
- ServiceBase lifecycle: avoid long blocking OnStart, handle OnStop with bounded cancellation; supervise background failures. Test under actual service identity, permissions and architecture. No service installation or production change without approval.
- Check IIS app pool CLR v4.0, pipeline mode, 32-bit setting, identity, app configuration transforms, authentication, app recycling, session behavior and deployment rollback.
- Verify OS support for exact Framework target (4.8 and 4.8.1 differ), installed runtime release key, target packs on build host, TLS policy, required native runtimes and deployment artifacts. Installed runtime is not build target.
- Capture baseline latency, memory, handle/thread counts or query plans before optimization. Use appropriate ETW/PerfView, Windows performance counters or SQL tools in approved environments. No fabricated benchmarks.
