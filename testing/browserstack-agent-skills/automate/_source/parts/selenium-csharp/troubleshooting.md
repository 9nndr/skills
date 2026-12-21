| `dotnet test` finishes with 0 tests run, or runs locally | An outdated `BrowserStack.TestAdapter`: update it to the current release (B2, step 1) |
| `NETSDK1045: The current .NET SDK does not support targeting .NET <n>` | The SDK is older than one of the project's targets: add `-p:TargetFrameworks=<the version given to -f>` (as in the sample run), or install the newer .NET SDK |
| `You must install or update .NET to run this application` | The project targets a .NET version that isn't installed: run with `-f <installed version>` |
| Android: `Unable to maximize window` | `Maximize()` on a real phone: guard it as in B2, step 3 |
| `No test matches the given testcase filter` at the end of the output | Harmless: the filter is also applied to the solution's other test assemblies. Judge the run by the API |
| Test host crashed with `JsonReaderException … AtomicFile`, or the output shows another project's tests | Another .NET SDK run is active on this machine (they share working files under `$TMPDIR/.browserstack/`): run one at a time, and trust the API |
| iOS: `FindElements` returns nothing right after a page load | Real iOS Safari doesn't apply the implicit wait to `FindElements`: the test needs an explicit wait (ask before changing it) |
| NuGet restore fails | Check access to `api.nuget.org` (corporate proxy or feed settings) |
| Sample build: `dotnet test` ends with 0 tests run | The filter is `TestCategory=…`: this sample's trait is `Category`, so use `--filter "Category=sample-test"` |
