Run one `dotnet test` at a time on a machine: two .NET SDK runs share working files
(Troubleshooting).

Build first: the SDK hooks into the test assembly at build time.

```bash
dotnet build <path/to/Tests.csproj>
dotnet test <path/to/Tests.csproj>          # add --filter "FullyQualifiedName~Login" for a subset
```

`dotnet test` prints no `View build` line: the dashboard link and each platform's result are in
`log/adapter.log` next to the `.csproj`.

If the project targets several frameworks, add `-f <newest installed>` (for example `-f net10.0`);
otherwise `dotnet test` also tries versions whose runtime isn't installed. If the restore then stops
with `NETSDK1045`, the SDK is older than one of the targets: for a single test project add
`-p:TargetFrameworks=<the same version>`; otherwise tell the user which .NET SDK to install. Don't add `-v q` or
`--nologo`-style quiet flags that hide the SDK's output.
