# Compiled examples

The SDK-style FrameworkSmoke console project targets net48 and net481 with C# 7.3. Ten original production-pattern snippets are directly linked or wrapped from source. FrameworkTests compiles all four NUnit/Moq/legacy/EF6 integration snippets against a small synthetic domain. JWT design notes are intentionally non-executable. The classic MSBuild project compiles Money on both targets. Run the generator with --check to prevent drift.

Windows:
```powershell
dotnet build tests/FrameworkSmoke/FrameworkSmoke.csproj -c Release
dotnet test tests/FrameworkTests/FrameworkTests.csproj -c Release --filter 'TestCategory!=Integration'
```
Execute both FrameworkSmoke.exe files under bin/Release/net48 and net481. Use Visual Studio MSBuild for ClassicSmoke.csproj with /p:TargetFrameworkVersion=v4.8 or v4.8.1. Windows CI performs these checks for both targets.

Smoke assertions exercise Money, WPF commands, presenter and WCF bindings. NUnit/Moq tests exercise async service behavior, presenter, synthetic characterization and result validation. EF6 query, ADO.NET, WCF and payment fragments are compile checks except WCF binding construction. No production DB, real endpoint, UI automation or payment gateway is contacted. Both targets can run on the same installed 4.8.1 runtime; this is not evidence of execution on an older 4.8 installation.

The two LocalDB integration cases compile but are excluded from default CI. To run them, provision a dedicated empty LocalDB schema for the synthetic domain with a unique DotNet48SkillTest_ database name, set DOTNET48_TEST_DB to its integrated-security enlisted connection string, and use --filter TestCategory=Integration. Review schema and test isolation; rollback covers only enlisted work. Do not point tests at production. No initializer creates or modifies a database automatically.

Fixture package sources: https://www.nuget.org/packages/Microsoft.NETFramework.ReferenceAssemblies/1.0.3 ; https://www.nuget.org/packages/EntityFramework/6.5.2 ; https://www.nuget.org/packages/NUnit/3.14.0 ; https://www.nuget.org/packages/Moq/4.20.72 ; https://www.nuget.org/packages/NUnit3TestAdapter/4.6.0 ; https://www.nuget.org/packages/Microsoft.NET.Test.Sdk/17.11.1
