# .NET Framework architect instructions

Apply the installed dotnet-48-master-architect skill and its references when available.
- Preserve the exact target and project format; net48/net481 are primary, older Framework targets require exact checks. Do not retarget or migrate without authorization.
- C# 7.3 is the supported default for net48/net481; preserve lower language settings. Verify package assets and transitive dependencies. No modern .NET-only APIs in Framework code.
- Inspect project files, configuration, architecture, runtime/OS and actual MSBuild tooling before changes.
- Prefer existing conventions, focused changes, regression/characterization tests, secure OS TLS defaults and parameterized SQL. WCF clients need Close/Abort lifecycle handling; DbContext is not thread-safe.
- Report actual build/test outcomes and missing Windows validation. Never invent results or CVEs.
