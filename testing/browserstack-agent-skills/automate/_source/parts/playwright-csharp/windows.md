**.NET on Windows:** set environment variables first instead of the `NAME=value dotnet …` prefix:
`$env:NoWarn = "NU1605"; $env:DOTNET_ROLL_FORWARD = "Major"; dotnet test --filter "Category=sample-test"`
(for your own tests, only `$env:DOTNET_ROLL_FORWARD = "Major"` when B1 calls for it). The sample's
Playwright pin (A4; keeps the file's BOM):
`$f = (Resolve-Path CSharp-Playwright-BrowserStack.csproj).Path; $t = [IO.File]::ReadAllText($f); $n = $t -replace '(Include="Microsoft\.Playwright(\.NUnit)?" Version=)"\*"', '$1"1.64.1"'; if ($n -ne $t) { [IO.File]::WriteAllText($f, $n, (New-Object Text.UTF8Encoding ([IO.File]::ReadAllBytes($f)[0] -eq 0xEF))) }; git diff -- CSharp-Playwright-BrowserStack.csproj`.
Find a desktop
Safari row: `Select-String -Path browserstack.yml -Pattern "browserName: *safari" -Context 3,0`.
Current SDK version:
`[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; (Invoke-RestMethod https://api.nuget.org/v3-flatcontainer/browserstack.testadapter/index.json).versions[-1]`.
Two .NET SDK runs on one machine share working files under `%TEMP%\.browserstack`: run one at a time.
