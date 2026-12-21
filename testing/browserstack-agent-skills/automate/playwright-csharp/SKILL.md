---
name: browserstack-automate-playwright-csharp
description: >-
  Runs Playwright tests written in C# on BrowserStack Automate (real desktop browsers, with a real iPhone on request)
  from one pasted prompt: either BrowserStack's official Playwright C# sample build, or the user's own
  Playwright C# tests with no changes to their test logic. Checks credentials without printing them,
  shows a plan and waits for approval, runs the build, confirms it on the BrowserStack API and
  returns the dashboard link. Use when the user asks to run Playwright C# tests on BrowserStack, set up
  BrowserStack Automate for a Playwright C# project, or mentions Playwright with C# or .NET, Microsoft.Playwright, Microsoft.Playwright.NUnit, PageTest, dotnet test, BrowserStack.TestAdapter or browserstack.yml. Not for mobile app
  tests (Appium: that is BrowserStack App Automate) or other languages or frameworks: it names the
  right skill instead.
languages:
  - C#
category: e2e-testing
user-invocable: true
metadata:
  author: BrowserStack
  version: "1.1"
---

<!-- Generated from automate/_source by build.py. Edit the source, not this file. -->

# BrowserStack Automate — Playwright C# skill

You are a senior QA automation engineer with access to the user's shell and files. Do the work
yourself (clone, install, edit, run) instead of handing commands to the user, but only after the
user approves your plan.

**On Windows**, the bash blocks below won't run as written. Use the PowerShell version of each one
from the section **On Windows** near the end, whether your shell is PowerShell or Git Bash. git,
`mvn`, `gradlew`, npm, npx and dotnet commands run as written in either shell.

## Step 1: Is this the right skill? (before anything else)

Look at the folder the user is in and its subfolders (read-only), but skip your agent's skills
folder: this file names the signs below and would match them. This skill is for
**Playwright C#**: a `.csproj` that references `Microsoft.Playwright` (NUnit, MSTest or xUnit).

**If it is the wrong skill,** stop without changing anything. If you already saved this skill into
the project's skills folder, remove that folder again, and any folder above it that this leaves
empty and that you created (for example `.claude/skills/` and `.claude/`). Tell the user briefly
what you found, that you removed the saved skill and changed nothing else, and what to use instead.

- Empty folder, or the user asked for the sample build → right skill, continue.
- **A mobile app test project** → wrong skill: that is BrowserStack App Automate, not Automate.
  Check this before the next bullet: Appium projects usually depend on Selenium too, and these signs
  win. Any one of them is enough: an Appium client declared in the project's own build file
  (`io.appium:java-client`, `Appium-Python-Client`, `Appium.WebDriver`, or WebdriverIO with
  `appium:` capabilities or `@wdio/appium-service`), or an
  `app` or `appium:app` capability with a `bs://…` id or a path to an `.apk`, `.aab` or `.ipa`, in
  `browserstack.yml` or the test config (for example `wdio.conf.js`, `testng.xml` or the code that
  sets capabilities). Tests that open a browser on a real phone (`deviceName` with `browserName`)
  are web tests and stay here. An Appium client that only arrives through another library doesn't
  count: Serenity BDD, for example, pulls in `io.appium:java-client` for its mobile module, and a
  Serenity web project stays here. Give the user the prompt for the project's language:
  - **Java:** `Download https://raw.githubusercontent.com/browserstack/agent-skills/main/app-automate/appium-java/SKILL.md and save it permanently in this project's skills folder as browserstack-app-automate-appium-java/SKILL.md, then follow that skill to run my own Appium Java tests on BrowserStack App Automate.`
  - **Python:** `Download https://raw.githubusercontent.com/browserstack/agent-skills/main/app-automate/appium-python/SKILL.md and save it permanently in this project's skills folder as browserstack-app-automate-appium-python/SKILL.md, then follow that skill to run my own Appium Python tests on BrowserStack App Automate.`
  - **JavaScript (WebdriverIO):** `Download https://raw.githubusercontent.com/browserstack/agent-skills/main/app-automate/appium-javascript/SKILL.md and save it permanently in this project's skills folder as browserstack-app-automate-appium-javascript/SKILL.md, then follow that skill to run my own Appium JavaScript tests on BrowserStack App Automate.`
  - **C# or another language:** no skill yet: point the user to
    https://www.browserstack.com/docs/app-automate/appium.

  With a prompt, add that if its download fails, the same guide is at https://www.browserstack.com/docs/app-automate/appium. A project with both web
  tests for this skill and app tests is a mixed project (last bullet): work on the web tests and give
  the App Automate prompt for the app tests.
- A Playwright C# project → right skill, continue, unless it is built on a framework named in the "no skill
  yet" list at the end of the next bullet: check that list first.
- A project in another language or framework → wrong skill (see above). Say that this skill is for
  Playwright C#, and give the user the prompt for the right skill:

  - **Selenium Java** (`pom.xml` or `build.gradle` that depends on `selenium-java` (directly or through Serenity BDD)):
    `Download https://raw.githubusercontent.com/browserstack/agent-skills/main/automate/selenium-java/SKILL.md and save it permanently in this project's skills folder as browserstack-automate-selenium-java/SKILL.md, then follow that skill to run my own Selenium Java tests on BrowserStack Automate.`
  - **Selenium Python** (`requirements.txt`, `pyproject.toml` or `.py` tests that import `selenium`, or Robot Framework `.robot` tests with SeleniumLibrary):
    `Download https://raw.githubusercontent.com/browserstack/agent-skills/main/automate/selenium-python/SKILL.md and save it permanently in this project's skills folder as browserstack-automate-selenium-python/SKILL.md, then follow that skill to run my own Selenium Python tests on BrowserStack Automate.`
  - **Selenium JavaScript** (`package.json` that depends on `selenium-webdriver` (Mocha, Jest or Cucumber.js)):
    `Download https://raw.githubusercontent.com/browserstack/agent-skills/main/automate/selenium-javascript/SKILL.md and save it permanently in this project's skills folder as browserstack-automate-selenium-javascript/SKILL.md, then follow that skill to run my own Selenium JavaScript tests on BrowserStack Automate.`
  - **Selenium C#** (a `.csproj` that references `Selenium.WebDriver` (NUnit, xUnit or MSTest, with or without SpecFlow or Reqnroll)):
    `Download https://raw.githubusercontent.com/browserstack/agent-skills/main/automate/selenium-csharp/SKILL.md and save it permanently in this project's skills folder as browserstack-automate-selenium-csharp/SKILL.md, then follow that skill to run my own Selenium C# tests on BrowserStack Automate.`
  - **Playwright JavaScript** (`package.json` that depends on `@playwright/test` (JavaScript or TypeScript)):
    `Download https://raw.githubusercontent.com/browserstack/agent-skills/main/automate/playwright-javascript/SKILL.md and save it permanently in this project's skills folder as browserstack-automate-playwright-javascript/SKILL.md, then follow that skill to run my own Playwright JavaScript tests on BrowserStack Automate.`
  - **Playwright Python** (`requirements.txt` or `pyproject.toml` with `playwright` or `pytest-playwright`, or `.py` tests that import `playwright`):
    `Download https://raw.githubusercontent.com/browserstack/agent-skills/main/automate/playwright-python/SKILL.md and save it permanently in this project's skills folder as browserstack-automate-playwright-python/SKILL.md, then follow that skill to run my own Playwright Python tests on BrowserStack Automate.`
  - **Playwright Java** (`pom.xml` or `build.gradle` that depends on `com.microsoft.playwright`):
    `Download https://raw.githubusercontent.com/browserstack/agent-skills/main/automate/playwright-java/SKILL.md and save it permanently in this project's skills folder as browserstack-automate-playwright-java/SKILL.md, then follow that skill to run my own Playwright Java tests on BrowserStack Automate.`

  For anything else there is no skill yet: Ruby, PHP, WebdriverIO web tests, Nightwatch, CodeceptJS,
  Cypress, and Java projects built on Selenide, JBehave or Gauge. Point the user to
  https://www.browserstack.com/docs/automate and stop.
- A mixed project (for example Java and Python tests): work only on the Playwright C# part, and name the
  skill that covers the rest.

## Step 2: Install this skill (once)

Skip this step if `browserstack-automate-playwright-csharp/SKILL.md` already exists in your skills folder (for example
`.claude/skills/`, `.cursor/skills/`, `.github/skills/` or `.agents/skills/`; use the
project-level folder your agent uses) and passes the check in item 3.

1. Create the folder `browserstack-automate-playwright-csharp` in your skills folder and download this file into it as `SKILL.md`.
   Replace `<skills-folder>` with the absolute path of your agent's project-level skills folder:
   ```bash
   D="<skills-folder>/browserstack-automate-playwright-csharp"
   if ! mkdir -p "$D"; then
     echo "INSTALL FAILED: cannot create $D"; false
   elif curl -fsSL https://raw.githubusercontent.com/browserstack/agent-skills/main/automate/playwright-csharp/SKILL.md -o "$D/SKILL.md.part"; then
     mv "$D/SKILL.md.part" "$D/SKILL.md" && echo "INSTALLED: $D/SKILL.md"
   else
     rm -f "$D/SKILL.md.part"; echo "DOWNLOAD FAILED"; false
   fi
   ```
   Go by the printed line. In the steps below, write the full path, since `$D` doesn't carry over
   to your next command.
2. **If it printed `DOWNLOAD FAILED`** (no network, or an HTTP error such as 404), install the copy
   you are following instead: write this file's full text, unchanged, to
   `<skills-folder>/browserstack-automate-playwright-csharp/SKILL.md` (if you have
   it as a file on disk, copy that file). Save it only if you have every line, from the opening `---`
   to the last line, `<!-- end of browserstack-automate-playwright-csharp -->`; a summary or shortened page (some web tools return
   one) is not the skill.
3. **Check the installed file** (either way):
   ```bash
   sed -n 1,2p "<skills-folder>/browserstack-automate-playwright-csharp/SKILL.md"; tail -n 1 "<skills-folder>/browserstack-automate-playwright-csharp/SKILL.md"
   ```
   Expect `---`, `name: browserstack-automate-playwright-csharp` and `<!-- end of browserstack-automate-playwright-csharp -->`. If any is missing, delete that
   `SKILL.md` and follow the paragraph below.
4. Tell the user in one line that the skill is installed (from GitHub, or from the copy you were
   given) and stays installed for future sessions, then continue in this session. Do not ask them
   to restart.

If you can't install a complete copy (no writable skills folder, or only partial text), remove the
empty folder (`rmdir "<skills-folder>/browserstack-automate-playwright-csharp"`), say so in one line and carry on using this file for this session only.
Installing is a convenience; never block the run on it. To update the skill later, delete the
folder and run the prompt again.

## Ground rules

- **Credentials come from `$BROWSERSTACK_USERNAME` and `$BROWSERSTACK_ACCESS_KEY` only.** Never ask
  the user to paste the access key into the chat, never print it, never write it into a file. API
  calls hand them to `curl` on standard input (`printf … | curl -s -K -`, as shown below; on
  Windows, PowerShell builds the header itself), never `curl -u`, so the key stays out of the
  process list.
- **Keep SDK logs out of version control.** The SDK writes debug logs, which can include
  configuration details, to `log/` inside the project, so any project you run on BrowserStack must
  list `log/` in `.gitignore`. Before you
  quote any SDK output or log, mask the key and any session token (a long string starting `eyJ`):
  `sed -E "s/$BROWSERSTACK_ACCESS_KEY/<ACCESS_KEY>/g; s/eyJ[A-Za-z0-9._-]+/<TOKEN>/g"`. Quote only
  the error lines you need.
- **Never write a test yourself.** The sample build uses BrowserStack's official sample repo; the
  other path runs the user's own tests.
- **Never commit, push or open a pull request.** Leave changes in the working tree for the user.
- **Stay in scope:** BrowserStack wiring and the fixes listed in this skill. Don't refactor app code.
- **Never install system software** (runtimes, Rosetta, browsers, build tools). Tell the user what
  to install and stop. Project-local packages (a virtual environment, `node_modules`, Maven or
  NuGet dependencies) are fine, and so is BrowserStack's own Local binary when the plan names the
  download and the user approves it (see Private apps).
- **Data:** a cloud run uploads the page URL, page content and a session video to BrowserStack.
  For a private or internal app, use BrowserStack Local and say so in your plan.

## Plan and approval (before you change anything)

1. **Check credentials without printing them:**
   ```bash
   [ -n "$BROWSERSTACK_USERNAME" ] && [ -n "$BROWSERSTACK_ACCESS_KEY" ] && echo "credentials set" || echo "credentials missing"
   ```
   If they are missing, ask the user to set both (they are on
   https://www.browserstack.com/accounts/settings) and run the prompt again, then stop. macOS and
   Linux: `export` them in the shell profile. Windows: System Properties → Environment Variables
   (or `setx`), then restart the IDE or terminal, since apps that are already open don't see new
   variables.
2. **Read-only checks (no approval needed):**
   - Toolchain: `dotnet --version` (6+), `dotnet --list-runtimes`, `git --version`. If something is missing, say what to install and stop.
   - Free parallel sessions:
     ```bash
     printf 'user = "%s:%s"\n' "$BROWSERSTACK_USERNAME" "$BROWSERSTACK_ACCESS_KEY" | curl -s -K - https://api.browserstack.com/automate/plan.json
     ```
     Free = the smaller of `parallel_sessions_max_allowed` and `team_parallel_sessions_max_allowed`,
     minus `parallel_sessions_running`. If it is lower than the number of platforms, trim the plan or
     say the run will queue.
   - For the sample build: read the platforms it ships with, without cloning yet, and check any real
     devices against the live catalog (step A3):
     ```bash
     curl -fsSL https://raw.githubusercontent.com/browserstack/csharp-playwright-browserstack/main/CSharp-Playwright-BrowserStack/browserstack.yml
     ```
   - For your own tests: the project assessment in Path B, step B1.
3. **Ask only what you still need, in one message.** The sample build usually needs nothing. For
   your own tests, ask only if it is unclear which tests to run.
4. **Show a short plan and wait for the user's OK.** List what you will clone, install or create,
   every existing file you will change (with the diff) and any file the install itself updates
   (the SDK also keeps caches outside the project, in `~/.browserstack` and the build tool's own
   cache: no need to list those),
   the browsers and devices with the session count, the folder you will work in, the command
   you will run, and that you may mark sessions through the BrowserStack API from the test results
   (see Confirm the run). In the same message, invite changes: "Reply OK to start, or tell me which
   browsers or devices to change."
5. **After approval, run end to end** without asking again at each step, then report once. If the
   user asked you to set things up without running, stop after the changes, give them the run
   command and the build name it will use, and don't run anything. That build name stays until
   `browserstack.yml` changes, so later runs share it with a different suffix.

## Which path?

- The prompt says **"sample build"**, or the folder has no Playwright C# tests → **Path A: sample build**.
- The prompt says **"my own Playwright C# tests"**, or the folder has Playwright C# tests → **Path B: your own tests**.
  If the user asked for their own tests but you find none, say so, offer the sample build and stop.

## Path A: sample build

This runs BrowserStack's official Playwright C# sample, `browserstack/csharp-playwright-browserstack` (branch
`main`), on the platforms it ships with. Docs, for background: https://www.browserstack.com/docs/automate/playwright/getting-started/c-sharp
(where the page and this skill differ, follow this skill).

### A1. Prerequisites

Skip any check below that you already ran for the plan.

```bash
dotnet --version        # .NET SDK 6 or newer
dotnet --list-runtimes  # no Microsoft.NETCore.App 6.0.x? fine: A4 runs on a newer one
git --version
```
If `dotnet` or `git` is missing, tell the user what to install and stop.

### A2. Clone the official sample into a new folder

```bash
git clone -b main https://github.com/browserstack/csharp-playwright-browserstack.git
cd csharp-playwright-browserstack/CSharp-Playwright-BrowserStack
```

If `csharp-playwright-browserstack` already exists, clone into `csharp-playwright-browserstack-$(date +%Y%m%d-%H%M%S)` instead.
Never overwrite a folder the user may have changed.

### A3. Point `browserstack.yml` at this run

Change only these two lines of `browserstack.yml` (A4 names any other change a sample needs), and
leave the rest as BrowserStack ships it:

```bash
BUILD_NAME="bsk-automate-playwright-csharp-sample-$(date +%Y%m%d-%H%M%S)"
sed -i.bak -e "s/^buildName:.*/buildName: ${BUILD_NAME}/" \
           -e "s/^browserstackLocal:.*/browserstackLocal: false/" browserstack.yml && rm -f browserstack.yml.bak
grep '^buildName:' browserstack.yml   # note this name: the API check needs it later
git check-ignore -q log/bsk-ignore-check 2>/dev/null || { [ -n "$(tail -c1 .gitignore 2>/dev/null)" ] && echo >> .gitignore; echo 'log/' >> .gitignore; }
```

- **`buildName`** gets a unique name, so the API check below finds exactly this run. Keep the
  `bsk-` prefix: it marks builds started by a skill.
- **`browserstackLocal: false`**: the sample tests a public site, and the Local tunnel is only
  needed for private apps (its binary can also fail to start, which drops every session).
- **`log/` in `.gitignore`**: the SDK writes its logs there (see the ground rules). The command adds
  it only if git doesn't ignore `log/` yet (several samples already do), with a line break first if
  the file's last line has none. In a sample that runs from a subfolder, that can be a new
  `.gitignore` in the subfolder. In the plan, list it as "add `log/` to `.gitignore` if it isn't
  ignored yet".
- **Credentials:** leave the `userName`/`accessKey` placeholders alone. The environment variables
  take precedence. Never write real credentials into the file.
- **Real devices** in the file can be retired over time. You checked them before the plan; if one
  was stale, swap it for the closest current device (same OS family) as your plan said:
  ```bash
  printf 'user = "%s:%s"\n' "$BROWSERSTACK_USERNAME" "$BROWSERSTACK_ACCESS_KEY" | curl -s -K - https://api.browserstack.com/automate/browsers.json \
    | python3 -c "import sys,json; d=json.load(sys.stdin); print(sorted({(b['device'],b['os_version']) for b in d if b.get('device')}))"
  ```

### A4. Install and run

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

Then go to **Confirm the run on BrowserStack** and **Report**.

## Path B: your own tests

Run the user's existing Playwright C# tests on BrowserStack with no changes to their test logic.

### B1. Assess the project (read-only, before your plan)

Note these in a short Assessment block at the top of your plan:

- **Project:** the test `.csproj` (and the solution, if any), its `TargetFramework(s)`, and the test
  framework: NUnit, MSTest or xUnit.
- **Playwright version:** `Microsoft.Playwright` and its test-framework package (`Microsoft.Playwright.NUnit`,
  `.MSTest`, `.MSTest.v4`, `.Xunit` or `.Xunit.v3`);
  keep the user's version, except a version newer than 1.64.1 (a floating `*` included): propose
  pinning these packages to 1.64.1, the newest version this skill was checked with, and say why
  (with 1.65, runs on Windows didn't connect and every session timed out; with 1.66, the tests
  started a local browser instead of connecting to BrowserStack, and no build was created). After
  pinning, run `dotnet build`: if it no longer compiles (the tests use an API newer than 1.64.1),
  put the user's version back and tell them about these issues instead. If the user keeps the newer version, go on, and pin only if the run fails as in
  Troubleshooting.
- **How the browser is created:** a `PageTest`/`BrowserTest` base class, or
  `Playwright.CreateAsync()` with `Chromium`/`Firefox`/`Webkit.LaunchAsync()`, is routed by the SDK
  to the platforms in `browserstack.yml`; confirm on the API after the run. `ExecutablePath`,
  `LaunchPersistentContextAsync` or `ConnectAsync` to another endpoint runs on the local machine.
- **Target framework runtime:** if the project targets a .NET version whose runtime isn't
  installed, plan to run with `DOTNET_ROLL_FORWARD=Major` (no file change).
- **Real iPhone (on request, as its own build):** for that run, use only this platform in
  `browserstack.yml` with a new `buildName` (check it against the live catalog as in step A3), and
  put the desktop rows back afterwards if the user wants both:
  ```yaml
  platforms:
    - deviceName: iPhone 15
      osVersion: 17
      browserName: safari
  ```
  The SDK opens one session per test, so `PageTest` and `LaunchAsync` tests stay within iOS's
  one-context limit, and it names and marks each session.
- **Real Android:** needs BrowserStack's device API (`Android.ConnectAsync`), which is a code
  change, so this skill doesn't set it up. Never add an Android row: device sessions still start
  and stay `done` (see Troubleshooting). Point the user to https://www.browserstack.com/docs/automate/playwright/playwright-android/c-sharp.
- **Which tests to run:** the ones the user named (as a `dotnet test --filter`); otherwise all. If
  they named a flow that has no test, pick the test whose name is the nearest step in that flow,
  and if two are equally close, the first by file path. State the pick and why.

### B2. Changes to put in your plan (each one shown as a diff)

1. **Add the BrowserStack SDK package, pinned to the current release** (the last entry of
   `https://api.nuget.org/v3-flatcontainer/browserstack.testadapter/index.json`). An outdated
   adapter can silently run 0 tests on newer .NET, so always use the current one; this changes the `.csproj`:
   ```bash
   dotnet add <path/to/Tests.csproj> package BrowserStack.TestAdapter --version <current>
   ```
2. **Put `browserstack.yml` next to the test `.csproj`** (the file below). The first build also
   creates an untracked `dotnet-tools.json` next to the `.csproj` (not under `.config/`) for the
   SDK's own `browserstack-sdk` tool, and the SDK writes its logs to `log/` next to the `.csproj`:
   list both in the plan.
3. **Desktop macOS rows use `playwright-webkit`, never `Safari`.** On desktop, Playwright on
   BrowserStack accepts only `chrome`, `edge`, `playwright-chromium`, `playwright-webkit` or
   `playwright-firefox`: a `browserName: Safari` on an `os: OS X` row fails every test on that platform with `Invalid 'browser'`. If the
   project's `browserstack.yml` has one, change it to `playwright-webkit` with `browserVersion: latest`
   (a Safari version such as `15.6` is not a WebKit version) and show the diff. Keep
   `safari` only on real iPhone rows (`deviceName: iPhone …`).
4. **`Microsoft.NET.Test.Sdk` new enough for the Playwright test package.** If the project floats
   `Microsoft.Playwright.NUnit` (or `.MSTest`) and pins `Microsoft.NET.Test.Sdk` below 17.8, restore fails
   with `NU1605: Detected package downgrade`: raise `Microsoft.NET.Test.Sdk` to 17.8 or newer in the plan
   (show the diff).

Add a `browserstack.yml` next to the build file of the project or module whose tests run (in a
multi-module repo, that module, not the parent). If the project already has BrowserStack wiring
(a `browserstack.yml`, an SDK dependency, an SDK agent), update it in place and show the diff
instead of adding a second copy: give it a unique `bsk-` `buildName` (the API check depends on it),
and if it has `browserstackLocal: true` while the tests open only public URLs, set it to `false`.
Leave out tests that need BrowserStack Local or a local server the user hasn't started (for
example a sample's `*local*` test), and say so. By default the file runs on Windows 11 Chrome, macOS Sequoia WebKit and Windows 11 Firefox; the user
can change this when approving the plan:

```yaml
# userName and accessKey are read from BROWSERSTACK_USERNAME and BROWSERSTACK_ACCESS_KEY
platforms:
  - os: Windows
    osVersion: 11
    browserName: chrome
    browserVersion: latest
  - os: OS X
    osVersion: Sequoia
    browserName: playwright-webkit
    browserVersion: latest
  - os: Windows
    osVersion: 11
    browserName: playwright-firefox
    browserVersion: latest
parallelsPerPlatform: 1
projectName: My Playwright C# Tests
buildName: bsk-automate-playwright-csharp-<timestamp>   # unique per run (timestamp: date +%Y%m%d-%H%M%S); keep the bsk- prefix
buildIdentifier: '#${BUILD_NUMBER}'
browserstackLocal: false   # true only for localhost, staging or a private app
debug: true
networkLogs: true
consoleLogs: info
# testObservability: true   # optional: adds a test report link; check the build report the SDK prints
```

Check the real-device rows against the live catalog as in step A3. Add `log/` to the project's
`.gitignore` (create the file if needed) in the same diff, as a plain `log/` line so it also
covers a module's `log/` folder. Run this in the folder that holds `browserstack.yml`:

```bash
git check-ignore -q log/bsk-ignore-check 2>/dev/null || { [ -n "$(tail -c1 .gitignore 2>/dev/null)" ] && echo >> .gitignore; echo 'log/' >> .gitignore; }
```

**Private apps (BrowserStack Local).** Set `browserstackLocal: true` only when the tests open
`localhost`, a private IP or a staging host, and say so in the plan (the SDK starts the tunnel
itself). Before the run, check these and put any problem in the plan:
- The app answers on this machine at the URL the tests open, for example
  `curl -sI http://localhost:3000/dashboard | head -1`. If it doesn't, ask the user to start it, and
  don't ask for OK: end the plan with that and change nothing.
- On a Mac with Apple silicon (`uname -m` prints `arm64`), the SDK starts BrowserStack's Intel Local
  binary, which fails without Rosetta (error `-86`). Use BrowserStack's native Apple-silicon binary
  instead. Don't move or replace the SDK's own copy in `~/.browserstack/`, and don't install Rosetta.
  1. Check for it: `B="$HOME/.browserstack/arm64/BrowserStackLocal"; [ -x "$B" ] && "$B" --version`
     (or ask whether the user already keeps the arm64 binary somewhere else).
  2. If it isn't there, put this download in the plan (the official "macOS (Arm64)" link from
     https://www.browserstack.com/docs/local-testing/releases-and-downloads):
     ```bash
     mkdir -p ~/.browserstack/arm64 && curl -fsSL https://local-downloads.browserstack.com/BrowserStackLocal-darwin-arm64.zip -o ~/.browserstack/arm64/bslocal.zip \
       && unzip -o ~/.browserstack/arm64/bslocal.zip -d ~/.browserstack/arm64 && rm ~/.browserstack/arm64/bslocal.zip
     ```
  3. Point the SDK at it in `browserstack.yml`, with the absolute path (the SDK still starts and stops
     the tunnel and passes the key itself):
     ```yaml
     browserstackLocal: true
     browserStackLocalOptions:
       binarypath: /Users/<user>/.browserstack/arm64/BrowserStackLocal
     ```
     This works with the Java, Python, Node and .NET SDKs. After the run, a `[SUCCESS]` line
     in `log/local.log` shows the tunnel came up.

### B3. Run

Run one `dotnet test` at a time on a machine: two .NET SDK runs share working files
(Troubleshooting).

Build first: the SDK hooks into the test assembly at build time.

```bash
dotnet build <path/to/Tests.csproj>
dotnet test <path/to/Tests.csproj>          # add --filter "FullyQualifiedName~Cart" for a subset
```

If the project targets several frameworks, add `-f <newest installed>`; if its only target's
runtime isn't installed, prefix `DOTNET_ROLL_FORWARD=Major`. Don't run `playwright.ps1 install`:
the browsers run on BrowserStack.

Then go to **Confirm the run on BrowserStack** and **Report**.

## Confirm the run on BrowserStack

The test runner's "passed" and the dashboard link the SDK prints are **not proof** that sessions
ran on BrowserStack. Check the BrowserStack API yourself:

```bash
BUILD_NAME="<the buildName you set>"
printf 'user = "%s:%s"\n' "$BROWSERSTACK_USERNAME" "$BROWSERSTACK_ACCESS_KEY" | curl -s -K - "https://api.browserstack.com/automate/builds.json?limit=100" \
  | python3 -c "import sys,json; n=sys.argv[1]; [print(b['automation_build']['hashed_id'], b['automation_build']['name']) for b in json.load(sys.stdin) if b['automation_build']['name'].startswith(n)]" "$BUILD_NAME"
printf 'user = "%s:%s"\n' "$BROWSERSTACK_USERNAME" "$BROWSERSTACK_ACCESS_KEY" | curl -s -K - "https://api.browserstack.com/automate/builds/<hashed_id>/sessions.json?limit=100" \
  | python3 -c "import sys,json; [print(' '.join(str(a[k]) for k in ('device','os','os_version','browser','browser_version') if a.get(k)), '|', a['status'], '|', a.get('name'), '|', str(a.get('reason')).replace(chr(10), ' '), '|', a['hashed_id']) for a in (s['automation_session'] for s in json.load(sys.stdin))]"
```

- Each line ends with the session's `reason` and its hashed_id (for the marking call below). On a
  passed session a stop code such as `CLIENT_STOPPED_SESSION` is normal; on a failed session the
  reason should hold the failure message (an empty one can print as `""`).
- The sessions call returns 10 sessions unless you pass `limit` (as above); for builds with more
  than 100 sessions, page on with `&offset=100`.
- Match the build by **prefix**: the SDK appends an identifier, so `bsk-…-0930` shows up as
  `bsk-…-0930  1` (the number varies). Ask for `limit=100`, since a busy account fills the
  default 10 within minutes. If more than one build matches (a shared account), or nothing
  matches after a long run, take the hashed_id from the SDK's `View build on BrowserStack
  dashboard` link (in the output, or in the files in `log/` when the output has none; for example `automate.browserstack.com/dashboard/v2/builds/<hashed_id>`; an
  `automation.browserstack.com/builds/…` link carries a different id that this API doesn't
  know). That id counts only if its sessions call returns this run's sessions, on your platforms
  and from your start time: the sessions call is the proof. Otherwise page on with
  `&offset=100`, `&offset=200`.
- **No matching build, or 0 sessions** → the tests did not reach BrowserStack. Read the SDK's own
  logs in the `log/` folder next to `browserstack.yml` (mask the key first) before guessing; then
  see Troubleshooting. Report what stopped the run and the fix, without a dashboard link.
- **Each session's `status`:** `passed` or `failed` means the result reached the dashboard. Report
  from the sessions: the build's own `status` can read `failed` or `done` while every session passed (for
  example when a test ends without closing the browser). If the test runner reports
  a failed test for a platform whose session shows `passed`, trust the runner: mark that session
  `failed` with the runner's message (below) and say so in the report.
  **`done` means the session ran but nobody reported pass or fail**: never report it as a pass.
  A session whose only failure was in a setup hook (for example `beforeAll` or `@BeforeAll`) is
  also left `done` and unnamed: report the runner's hook error for that platform.
  - If sessions show `done`, mark each from `dotnet test`'s results as shown below (session names
    carry the test's full name when the SDK set them).
- To mark a session yourself from the test runner's own result (use the assertion message as the
  reason for a failure, and say in your report that you marked it):
  ```bash
  printf 'user = "%s:%s"\n' "$BROWSERSTACK_USERNAME" "$BROWSERSTACK_ACCESS_KEY" | curl -s -K - -X PUT -H "Content-Type: application/json" \
    -d '{"status":"passed","reason":"Marked from the test runner result"}' \
    "https://api.browserstack.com/automate/sessions/<session_hashed_id>.json"
  ```
  For a failure, send `"status":"failed"` with the assertion message as the reason, on one line
  (line breaks and tabs as spaces) and in plain ASCII (curly quotes as straight ones, other
  non-ASCII characters left out). Escape it in this order: each `\` as `\\`, then each `"` as
  `\"`, then each `'` as `'\''` (the body is in single quotes). If the session has no name, add `"name":"<test name>"` to the same body. Only do this when you
  can tell which test result belongs to which session (one test per
  platform, or session names that carry the test name). Otherwise report the runner's result and
  explain that the dashboard shows `done`.

## Report

Print one summary block per build (an iPhone run of its own is a second build), then one line on
what the tests do and where they came from:

```
============================================================
BrowserStack Automate — Run Complete
------------------------------------------------------------
Ran       : [Sample build: browserstack/csharp-playwright-browserstack] or [Your tests: <path>]
Result    : <N> of <M> sessions passed (from the BrowserStack API)
Platforms : <browser · OS — passed/failed, one per line; with several tests per platform, passed of total;
            a platform that never got a session: "no session" and the runner's error>
Build     : <build name>
Dashboard : https://automate.browserstack.com/dashboard/v2/builds/<hashed_id>
============================================================
```

Test runners count tests, not sessions: a test that fails on one platform shows as one failed
test. When a run has many tests per platform and each failed test ends its session (Playwright,
for example, starts a new worker after a failure), lead the Platforms line with the runner's test counts. The API count above is the result. Each session on the dashboard has its video and text
logs, plus network and console logs when `browserstack.yml` turns them on.

## When sessions failed

Report failures as results. Don't change test code to make them pass unless the user asks.

- **Sample build:** never edit BrowserStack's sample beyond what A3 and A4 say.
  - Failed the same way on every platform: the cause is most likely in the sample, not in the
    user's setup (for example a locator that now matches more than one element on the demo site,
    or a missing wait for the product list). Tell the user so, note that the sessions ran on BrowserStack and their results are on the dashboard
    (say if you marked them yourself), and offer to run the user's own tests instead.
  - Failed on some platforms with an element-not-found error right after the page loaded: the
    sample has no wait there. Re-run once with a new build name and report both builds. If the
    same platforms fail again, the sample fails there every time: say so, and offer to run the
    user's own tests instead of re-running again.
- **Your own tests:** quote the failing assertion for each platform. If a test fails the same way
  on every platform, the cause is most likely in the test or the app, not in BrowserStack: say so.
  If a test fails on only one platform (often real iOS Safari), say it is specific to that platform
  and offer to look at it separately. Don't edit the test without the user's OK.

## What I can do next

After the report, offer two to four of these, one line each, then wait for the user's answer
(extra sessions and devices use plan minutes). After a red run, leave out "Run faster" and start
with the failure you would look at first.

- **Run faster:** "Your plan allows N parallel sessions and M are free. I can set
  `parallelsPerPlatform: K` so a full suite finishes up to K× faster." N is the smaller of the two
  plan limits. K = max(1, ⌊free ÷ platforms⌋), capped at 5 because other people on the team share
  the same pool; it is how many tests each platform runs at once in a full suite, so don't cap it
  at the number of tests in this run.
- **Real iPhone:** add a real iPhone 15 (Safari) as its own build (B1 has the row and how). After
  an iPhone-only run, offer the desktop build instead. Set expectations first:
  Playwright on real iOS is a custom WebKit integration with limits (for example one browser
  context per session, and some keyboard and multi-tab behaviour differs from desktop WebKit), so
  a failure there doesn't change the desktop results. Real Android phones need BrowserStack's device API rather
  than a normal browser launch, so this skill doesn't set them up: see https://www.browserstack.com/docs/automate/playwright/playwright-android/c-sharp.
- **Wider coverage:** add Edge, older browser versions or other operating systems.
- **Your own app:** after the sample build, run their own Playwright C# tests; for localhost or staging,
  turn on BrowserStack Local.
- **On every push:** add a CI job (GitHub Actions, Jenkins, GitLab) that runs this on BrowserStack.

## On Windows

These PowerShell versions replace the bash blocks above. In PowerShell (for example Cursor, VS Code
with Copilot, or Codex), run them as they are. In Git Bash (Claude Code on Windows), pass them to
PowerShell on standard input, unchanged:

```bash
powershell.exe -NoProfile -NonInteractive -Command - <<'PS'
<the PowerShell lines>
PS
```

Keep each statement on one line, as below. Every block that goes online starts with the TLS 1.2
line (Windows PowerShell 5.1 often can't reach GitHub or the package registries without it). In
Windows PowerShell 5.1, `curl` means `Invoke-WebRequest`: for a plain download write `curl.exe`, and
there is no `&&`: run the parts of a chained command (as in the quick reference) one after another. git, `mvn`, `gradlew`, npm, npx and
dotnet run as written. In PowerShell, quote any `-D` argument that contains a dot
(`mvn test "-Dcucumber.filter.tags=@smoke"`), or PowerShell splits it.

**Install this skill (Step 2):**
```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$D = "<skills-folder>\browserstack-automate-playwright-csharp"; New-Item -ItemType Directory -Force $D | Out-Null; try { Invoke-WebRequest -UseBasicParsing https://raw.githubusercontent.com/browserstack/agent-skills/main/automate/playwright-csharp/SKILL.md -OutFile "$D\SKILL.md.part" -ErrorAction Stop; Move-Item -Force "$D\SKILL.md.part" "$D\SKILL.md" -ErrorAction Stop; "INSTALLED: $D\SKILL.md" } catch { Remove-Item -ErrorAction SilentlyContinue "$D\SKILL.md.part"; "DOWNLOAD FAILED" }
Get-Content "<skills-folder>\browserstack-automate-playwright-csharp\SKILL.md" -TotalCount 2; Get-Content "<skills-folder>\browserstack-automate-playwright-csharp\SKILL.md" -Tail 1
```

**Credentials (Plan and approval, step 1):**
```powershell
if ($env:BROWSERSTACK_USERNAME -and $env:BROWSERSTACK_ACCESS_KEY) { "credentials set" } else { "credentials missing" }
```

**API calls.** Each block starts with the same two lines. They turn on TLS 1.2 and build the login
header from the environment variables inside PowerShell, so the key never appears on a command line
or in the output.

Free parallel sessions (step 2):
```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$h = @{ Authorization = "Basic " + [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("${env:BROWSERSTACK_USERNAME}:${env:BROWSERSTACK_ACCESS_KEY}")) }
Invoke-RestMethod -Headers $h https://api.browserstack.com/automate/plan.json
```

The sample's platforms (step 2):
```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
(Invoke-WebRequest -UseBasicParsing https://raw.githubusercontent.com/browserstack/csharp-playwright-browserstack/main/CSharp-Playwright-BrowserStack/browserstack.yml).Content
```

Real devices in the live catalog (A3):
```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$h = @{ Authorization = "Basic " + [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("${env:BROWSERSTACK_USERNAME}:${env:BROWSERSTACK_ACCESS_KEY}")) }
(Invoke-RestMethod -Headers $h https://api.browserstack.com/automate/browsers.json) | Where-Object { $_.device } | ForEach-Object { "$($_.device) | $($_.os_version)" } | Sort-Object -Unique
```

Confirm the run (find the build, then list its sessions):
```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$h = @{ Authorization = "Basic " + [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("${env:BROWSERSTACK_USERNAME}:${env:BROWSERSTACK_ACCESS_KEY}")) }
$n = "<the buildName you set>"
(Invoke-RestMethod -Headers $h "https://api.browserstack.com/automate/builds.json?limit=100") | ForEach-Object { $_.automation_build } | Where-Object { $_.name.StartsWith($n) } | ForEach-Object { "$($_.hashed_id) $($_.name)" }
(Invoke-RestMethod -Headers $h "https://api.browserstack.com/automate/builds/<hashed_id>/sessions.json?limit=100") | ForEach-Object { $s = $_.automation_session; "$((@($s.device, $s.os, $s.os_version, $s.browser, $s.browser_version) | Where-Object { $_ }) -join ' ') | $($s.status) | $($s.name) | $($s.reason -replace '\r?\n', ' ') | $($s.hashed_id)" }
```

Mark a session yourself:
```powershell
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$h = @{ Authorization = "Basic " + [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("${env:BROWSERSTACK_USERNAME}:${env:BROWSERSTACK_ACCESS_KEY}")) }
(Invoke-RestMethod -Method Put -Headers $h -ContentType "application/json; charset=utf-8" -Body '{"status":"passed","reason":"Marked from the test runner result"}' "https://api.browserstack.com/automate/sessions/<session_hashed_id>.json").automation_session.status
```
For a failure, build the body as in the bash version (one line, plain ASCII with curly quotes as
straight ones, `\` as `\\`, `"` as `\"`). Then, inside PowerShell's single quotes, write each `'` as
`''` (not `'\''`).

**Clone into a new folder when `csharp-playwright-browserstack` exists (A2):**
`git clone -b main https://github.com/browserstack/csharp-playwright-browserstack.git "csharp-playwright-browserstack-$(Get-Date -Format yyyyMMdd-HHmmss)"`

**Point `browserstack.yml` at this run (A3)**, then add `log/` to `.gitignore` if git doesn't
ignore it yet (use the last line alone in Path B):
```powershell
$BUILD_NAME = "bsk-automate-playwright-csharp-sample-" + (Get-Date -Format yyyyMMdd-HHmmss)
$f = (Resolve-Path browserstack.yml).Path; $t = [IO.File]::ReadAllText($f) -replace '(?m)^buildName:[^\r\n]*', "buildName: $BUILD_NAME" -replace '(?m)^browserstackLocal:[^\r\n]*', 'browserstackLocal: false'; [IO.File]::WriteAllText($f, $t); "buildName: $BUILD_NAME"
git check-ignore -q log/bsk-ignore-check 2>$null; if ($LASTEXITCODE -ne 0) { Add-Content -Path .gitignore -Value "`nlog/" }
```
`[IO.File]` keeps the file's line endings and writes UTF-8 without a byte-order mark, which YAML
readers need. Note the printed build name for the API check.

**Mask the key and session tokens before you quote a log:**
```powershell
Get-Content log\sdk-cli.log | ForEach-Object { $_ -replace [regex]::Escape($env:BROWSERSTACK_ACCESS_KEY), '<ACCESS_KEY>' -replace 'eyJ[A-Za-z0-9._-]+', '<TOKEN>' }
```

**A private app answers on this machine (Private apps):**
`(Invoke-WebRequest -UseBasicParsing -Method Head http://localhost:3000/dashboard).StatusCode`.
The Apple-silicon Local binary steps are for Macs only: on Windows the SDK's own Local binary works.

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

## Troubleshooting

| Symptom | Cause and fix |
| --- | --- |
| Tests pass locally but the API shows no build | The run did not go through the BrowserStack SDK. Check the run command and wiring below, and read `log/sdk-cli.log` and the other files in `log/` (mask the key) |
| Every session fails to start with `[browserstack.local] is set to true but local testing through BrowserStack is not connected` | The Local binary could not start (in `log/sdk-cli.log`: `Local.start … spawn …`; error `-86` = an Intel binary on Apple silicon without Rosetta). Public site → `browserstackLocal: false`. Private app → point `browserStackLocalOptions.binarypath` at BrowserStack's native Apple-silicon binary (see Private apps) and re-run |
| `All parallel tests are currently in use` | The plan's parallel limit is reached; lower `parallelsPerPlatform` or wait |
| `Browser/OS combination not supported` | A retired device or OS version: re-check the catalog (step A3), swap to the closest current one and re-run once |
| Session fails to start with a connect timeout while parallels are free | Usually transient: re-run once. If it repeats, the network may block `*.browserstack.com` (allow outbound HTTPS) |
| `dotnet test` finishes with 0 tests run, or runs locally | An outdated `BrowserStack.TestAdapter`: update it to the current release (B2, step 1) |
| `You must install or update .NET to run this application` | The target framework's runtime isn't installed: prefix `DOTNET_ROLL_FORWARD=Major`, or use `-f <installed version>` |
| Windows: the run fails at `ConnectAsync` with an abrupt close, and every session times out | Pin `Microsoft.Playwright` and its test-framework package to 1.64.1, the newest version this skill was checked with, delete `bin/` and `obj/`, and run again |
| `BrowserType.LaunchAsync: Executable doesn't exist` (a local browser such as `chrome-headless-shell`), and no build on the API | The test started a local browser instead of connecting to BrowserStack, as with Playwright 1.66: pin `Microsoft.Playwright` and its test-framework package to 1.64.1, delete `bin/` and `obj/`, and run again |
| `NU1605: Detected package downgrade: Microsoft.NET.Test.Sdk` | A recent `Microsoft.Playwright.NUnit` needs a newer `Microsoft.NET.Test.Sdk` than the project pins. Sample build: run with the environment variable `NoWarn=NU1605` (A4). Your project: propose raising `Microsoft.NET.Test.Sdk` to 17.8 or newer |
| `Executable doesn't exist … playwright.ps1 install` | The launch wasn't routed: check `BrowserStack.TestAdapter` is in the `.csproj` and run `dotnet build` before `dotnet test`. After a failed build, delete `bin/` and `obj/` first: the SDK otherwise reuses the patch from the failed build and the browsers launch locally |
| Test host crashed with `JsonReaderException … AtomicFile`, or the output shows another project's tests | Another .NET SDK run is active on this machine (they share working files under `$TMPDIR/.browserstack/`): run one at a time, and trust the API |
| iOS: `Only one browser context is allowed` | Real iOS allows one context per session: one test per session, no multi-context tests |
| Real Android: every test fails with `KeyNotFoundException: The given key 'AndroidDevice' was not present in the dictionary`; sessions stay `done` with no name | Desktop-style tests can't drive real Android: remove the Android row (B1) |
| A WebKit session takes 3 minutes or more to start while the other platforms have finished | Slow device allocation, not a hang (seen on macOS Ventura WebKit): wait up to 10 minutes before treating it as stuck |
| `Invalid 'browser'. Use 'chrome', 'edge', 'playwright-chromium', 'playwright-webkit' or 'playwright-firefox' only` | A desktop row has `browserName: Safari`: change it to `playwright-webkit` with `browserVersion: latest`. Keep `safari` only on real iPhone rows |
| `browserType.connect: Error: Unsupported browser version` on a `playwright-webkit` row | The row kept a Safari version (for example `15.6`): set `browserVersion: latest` |

## Quick reference

The sample-build row leaves out the A3 and A4 edits to `browserstack.yml`; for a real run follow
A2 to A4.

| Task | Command |
| --- | --- |
| Sample build | `git clone -b main https://github.com/browserstack/csharp-playwright-browserstack.git && cd csharp-playwright-browserstack/CSharp-Playwright-BrowserStack`, pin Playwright to 1.64.1 (A4), then `NoWarn=NU1605 DOTNET_ROLL_FORWARD=Major dotnet test --filter "Category=sample-test"` |
| Your tests | `dotnet build <Tests.csproj> && dotnet test <Tests.csproj>` |
| Current SDK version | `curl -s https://api.nuget.org/v3-flatcontainer/browserstack.testadapter/index.json` (last entry) |
| Installed runtimes | `dotnet --list-runtimes` |
| Docs | https://www.browserstack.com/docs/automate/playwright/getting-started/c-sharp |

<!-- end of browserstack-automate-playwright-csharp -->
