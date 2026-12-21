Run one `dotnet test` at a time on a machine: two .NET SDK runs share working files
(Troubleshooting).

Before running, pin Playwright in the sample's `.csproj`. Besides `browserstack.yml`, it is the only
change this skill makes to the sample: list it in the plan, and show the diff once applied. The
sample floats `Microsoft.Playwright` and `Microsoft.Playwright.NUnit` to the latest release
(`Version="*"`). Pin both to 1.64.1, the newest Playwright this skill was checked with on every OS
(with Playwright 1.65, runs on Windows don't connect and every session times out; with 1.66, the
test starts a local browser instead of connecting to BrowserStack, and no build is created).

```bash
sed -i.bak -E 's/(Include="Microsoft\.Playwright(\.NUnit)?" Version=)"\*"/\1"1.64.1"/' CSharp-Playwright-BrowserStack.csproj && rm -f CSharp-Playwright-BrowserStack.csproj.bak
git diff -- CSharp-Playwright-BrowserStack.csproj
```

If the diff is empty, BrowserStack has pinned the sample already: carry on without the change.

`Microsoft.Playwright.NUnit` needs a newer `Microsoft.NET.Test.Sdk` than the sample pins, so restore
stops with `NU1605: Detected package downgrade`; and the sample targets `net6.0`. Both are handled
with environment variables, without changing another file:

```bash
NoWarn=NU1605 DOTNET_ROLL_FORWARD=Major dotnet test --filter "Category=sample-test"
```

`NoWarn` must be an environment variable, not `-p:NoWarn`, because the SDK runs its own restore.
With a 6.0 runtime installed, drop `DOTNET_ROLL_FORWARD=Major`. On Windows, see **On Windows**.
The BrowserStack SDK (the
`BrowserStack.TestAdapter` package already in the project) runs `SampleTest` (adds a product to
the cart on bstackdemo.com and checks the cart) on every platform in `browserstack.yml` (desktop
Chrome, WebKit and Firefox), in parallel. The build also creates an untracked `dotnet-tools.json`
next to the `.csproj` (not under `.config/`) for the SDK's own `browserstack-sdk` tool: list it in
the plan. Warnings that `net6.0` is out of support are harmless.
If a first attempt failed, delete `bin/` and `obj/` before running again (see Troubleshooting).

When you read the sample's `browserstack.yml` for the plan, look for a `browserName: Safari` on a
desktop (`os:`) row. If there is one, list the change to `playwright-webkit` with
`browserVersion: latest` in the plan, and make it after cloning, before running (find it with
`grep -niB3 "browserName: *safari" browserstack.yml`); `safari` stays only on real iPhone rows.
