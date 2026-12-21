**.NET on Windows:** dotnet runs as written. Current SDK version:
`[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; (Invoke-RestMethod https://api.nuget.org/v3-flatcontainer/browserstack.testadapter/index.json).versions[-1]`.
Two .NET SDK runs on one machine share working files under `%TEMP%\.browserstack`: run one at a time.
