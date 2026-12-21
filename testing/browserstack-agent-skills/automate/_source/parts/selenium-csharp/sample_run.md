Run one `dotnet test` at a time on a machine: two .NET SDK runs share working files
(Troubleshooting).

The sample project targets several .NET versions (`net6.0` to `net10.0`). Run it on the newest one
that both the SDK (`dotnet --version`; SDK 8 targets up to `net8.0`) and an installed runtime
(`dotnet --list-runtimes`) support, for example `net10.0`, and name it in both places:

```bash
dotnet test --filter "Category=sample-test" -f net10.0 -p:TargetFrameworks=net10.0
```

`-p:TargetFrameworks` makes the restore and the build use only that version. With `-f` alone, an SDK
older than the sample's newest target (for example SDK 8) stops with `NETSDK1045`.

Use `Category=`, not `TestCategory=`: this sample's trait is `Category`, so
`--filter TestCategory=sample-test` matches no test and 0 tests would run. The BrowserStack SDK (the
`BrowserStack.TestAdapter` package already in the project) runs `SampleTest` (adds a product to
the cart on bstackdemo.com and checks the cart, waiting for each element) with xUnit on every
platform in `browserstack.yml`, in parallel, and names and marks each session itself. `dotnet test` prints one `Passed! … Total: 1` line however
many platforms run, and no `View build` line: each platform's result and the `View build on
BrowserStack dashboard` line are in `log/adapter.log`, so judge the run by the API. The build also
adds the SDK's own `browserstack-sdk` tool to the sample's `.config/dotnet-tools.json`: list it in the plan.
