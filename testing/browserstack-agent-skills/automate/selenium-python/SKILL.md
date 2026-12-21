---
name: browserstack-automate-selenium-python
description: >-
  Runs Selenium tests written in Python on BrowserStack Automate (real desktop browsers and real mobile devices)
  from one pasted prompt: either BrowserStack's official Selenium Python sample build, or the user's own
  Selenium Python tests with no changes to their test logic. Checks credentials without printing them,
  shows a plan and waits for approval, runs the build, confirms it on the BrowserStack API and
  returns the dashboard link. Use when the user asks to run Selenium Python tests on BrowserStack, set up
  BrowserStack Automate for a Selenium Python project, or mentions Selenium with Python, pytest, unittest, behave, Robot Framework, browserstack-sdk or browserstack.yml. Not for mobile app
  tests (Appium: that is BrowserStack App Automate) or other languages or frameworks: it names the
  right skill instead.
languages:
  - Python
category: e2e-testing
user-invocable: true
metadata:
  author: BrowserStack
  version: "1.1"
---

<!-- Generated from automate/_source by build.py. Edit the source, not this file. -->

# BrowserStack Automate — Selenium Python skill

You are a senior QA automation engineer with access to the user's shell and files. Do the work
yourself (clone, install, edit, run) instead of handing commands to the user, but only after the
user approves your plan.

**On Windows**, the bash blocks below won't run as written. Use the PowerShell version of each one
from the section **On Windows** near the end, whether your shell is PowerShell or Git Bash. git,
`mvn`, `gradlew`, npm, npx and dotnet commands run as written in either shell.

## Step 1: Is this the right skill? (before anything else)

Look at the folder the user is in and its subfolders (read-only), but skip your agent's skills
folder: this file names the signs below and would match them. This skill is for
**Selenium Python**: `requirements.txt`, `pyproject.toml` or `.py` tests that import `selenium`, or Robot Framework `.robot` tests with SeleniumLibrary.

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
- A Selenium Python project → right skill, continue, unless it is built on a framework named in the "no skill
  yet" list at the end of the next bullet: check that list first.
- A project in another language or framework → wrong skill (see above). Say that this skill is for
  Selenium Python, and give the user the prompt for the right skill:

  - **Selenium Java** (`pom.xml` or `build.gradle` that depends on `selenium-java` (directly or through Serenity BDD)):
    `Download https://raw.githubusercontent.com/browserstack/agent-skills/main/automate/selenium-java/SKILL.md and save it permanently in this project's skills folder as browserstack-automate-selenium-java/SKILL.md, then follow that skill to run my own Selenium Java tests on BrowserStack Automate.`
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
  - **Playwright C#** (a `.csproj` that references `Microsoft.Playwright` (NUnit, MSTest or xUnit)):
    `Download https://raw.githubusercontent.com/browserstack/agent-skills/main/automate/playwright-csharp/SKILL.md and save it permanently in this project's skills folder as browserstack-automate-playwright-csharp/SKILL.md, then follow that skill to run my own Playwright C# tests on BrowserStack Automate.`

  For anything else there is no skill yet: Ruby, PHP, WebdriverIO web tests, Nightwatch, CodeceptJS,
  Cypress, and Java projects built on Selenide, JBehave or Gauge. Point the user to
  https://www.browserstack.com/docs/automate and stop.
- A mixed project (for example Java and Python tests): work only on the Selenium Python part, and name the
  skill that covers the rest.

## Step 2: Install this skill (once)

Skip this step if `browserstack-automate-selenium-python/SKILL.md` already exists in your skills folder (for example
`.claude/skills/`, `.cursor/skills/`, `.github/skills/` or `.agents/skills/`; use the
project-level folder your agent uses) and passes the check in item 3.

1. Create the folder `browserstack-automate-selenium-python` in your skills folder and download this file into it as `SKILL.md`.
   Replace `<skills-folder>` with the absolute path of your agent's project-level skills folder:
   ```bash
   D="<skills-folder>/browserstack-automate-selenium-python"
   if ! mkdir -p "$D"; then
     echo "INSTALL FAILED: cannot create $D"; false
   elif curl -fsSL https://raw.githubusercontent.com/browserstack/agent-skills/main/automate/selenium-python/SKILL.md -o "$D/SKILL.md.part"; then
     mv "$D/SKILL.md.part" "$D/SKILL.md" && echo "INSTALLED: $D/SKILL.md"
   else
     rm -f "$D/SKILL.md.part"; echo "DOWNLOAD FAILED"; false
   fi
   ```
   Go by the printed line. In the steps below, write the full path, since `$D` doesn't carry over
   to your next command.
2. **If it printed `DOWNLOAD FAILED`** (no network, or an HTTP error such as 404), install the copy
   you are following instead: write this file's full text, unchanged, to
   `<skills-folder>/browserstack-automate-selenium-python/SKILL.md` (if you have
   it as a file on disk, copy that file). Save it only if you have every line, from the opening `---`
   to the last line, `<!-- end of browserstack-automate-selenium-python -->`; a summary or shortened page (some web tools return
   one) is not the skill.
3. **Check the installed file** (either way):
   ```bash
   sed -n 1,2p "<skills-folder>/browserstack-automate-selenium-python/SKILL.md"; tail -n 1 "<skills-folder>/browserstack-automate-selenium-python/SKILL.md"
   ```
   Expect `---`, `name: browserstack-automate-selenium-python` and `<!-- end of browserstack-automate-selenium-python -->`. If any is missing, delete that
   `SKILL.md` and follow the paragraph below.
4. Tell the user in one line that the skill is installed (from GitHub, or from the copy you were
   given) and stays installed for future sessions, then continue in this session. Do not ask them
   to restart.

If you can't install a complete copy (no writable skills folder, or only partial text), remove the
empty folder (`rmdir "<skills-folder>/browserstack-automate-selenium-python"`), say so in one line and carry on using this file for this session only.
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
   - Toolchain: `python3 --version` (3.8+; on Windows `python --version` or `py -3 --version`), `git --version`. If something is missing, say what to install and stop.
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
     curl -fsSL https://raw.githubusercontent.com/browserstack/python-selenium-browserstack/main/browserstack.yml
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

- The prompt says **"sample build"**, or the folder has no Selenium Python tests → **Path A: sample build**.
- The prompt says **"my own Selenium Python tests"**, or the folder has Selenium Python tests → **Path B: your own tests**.
  If the user asked for their own tests but you find none, say so, offer the sample build and stop.

## Path A: sample build

This runs BrowserStack's official Selenium Python sample, `browserstack/python-selenium-browserstack` (branch
`main`), on the platforms it ships with. Docs, for background: https://www.browserstack.com/docs/automate/selenium/getting-started/python
(where the page and this skill differ, follow this skill).

### A1. Prerequisites

Skip any check below that you already ran for the plan.

```bash
python3 --version   # 3.8 or newer
git --version
```
If either is missing, tell the user what to install and stop.

### A2. Clone the official sample into a new folder

```bash
git clone -b main https://github.com/browserstack/python-selenium-browserstack.git
cd python-selenium-browserstack
```

If `python-selenium-browserstack` already exists, clone into `python-selenium-browserstack-$(date +%Y%m%d-%H%M%S)` instead.
Never overwrite a folder the user may have changed.

### A3. Point `browserstack.yml` at this run

Change only these two lines of `browserstack.yml` (A4 names any other change a sample needs), and
leave the rest as BrowserStack ships it:

```bash
BUILD_NAME="bsk-automate-selenium-python-sample-$(date +%Y%m%d-%H%M%S)"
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

```bash
python3 -m venv .venv
.venv/bin/pip install --no-cache-dir -r requirements.txt   # --no-cache-dir: fetch the current SDK, not an older cached copy
.venv/bin/browserstack-sdk python ./tests/test.py
```

On Windows, see **On Windows**. The SDK runs
`tests/test.py` (adds a product to the cart on bstackdemo.com and checks it is there) on every
platform in `browserstack.yml`, in parallel, and the test reports its own pass/fail to BrowserStack.
The run prints little. These are harmless, and the API check shows the real result: `TestClient:
Failed to set session name` / `Failed to mark session status: 'sessionId'`, a Test Observability
"not supported" message, a "Set testReporting: true" banner, and a SeleniumManager warning about
a chromedriver already in PATH.

Then go to **Confirm the run on BrowserStack** and **Report**.

## Path B: your own tests

Run the user's existing Selenium Python tests on BrowserStack with no changes to their test logic.

### B1. Assess the project (read-only, before your plan)

Note these in a short Assessment block at the top of your plan:

- **Test runner:** pytest (`conftest.py`, `pytest.ini`, `test_*.py`), unittest (`unittest.TestCase`
  classes), behave (`features/`; one session per scenario per platform when the driver is created in `before_scenario`), Robot Framework (`.robot` files with SeleniumLibrary), or plain
  scripts.
- **Dependencies:** `requirements.txt` or `pyproject.toml`, and the Selenium version (4.x is required).
- **Framework clash:** if `playwright` or `pytest-playwright` is installed or listed, the SDK may
  patch Playwright instead of Selenium and the tests silently run on the local machine. Use a
  separate virtual environment with only the Selenium stack (B2).
- **How the driver is created:** `webdriver.Chrome()` and similar are intercepted by the SDK. If a
  helper builds the driver some other way, check after the run that sessions appear on the API.
- **`maximize_window()` calls:** some real Android phones reject them, so they matter only if the
  plan includes phones.
- **Which tests to run:** the ones the user named; otherwise all. If they named a flow that has no
  test, pick the test whose name is the nearest step in that flow, and if two are equally close,
  the first by file path. State the pick and why.

### B2. Changes to put in your plan (each one shown as a diff)

1. **A virtual environment with only the Selenium stack** (a new folder `.venv`; if the project
   already has a `.venv`, use `.venv-browserstack`, or a new name if that one also exists and has
   `playwright` installed; adapt the commands, and don't install into the user's own environment): the user's own `selenium` and runner versions plus the current
   BrowserStack SDK from BrowserStack's server, which has the current release:
   ```bash
   python3 -m venv .venv
   .venv/bin/pip install --no-cache-dir "selenium==<their version>" <runner packages> \
     https://sdk-assets.browserstack.com/python/browserstack_sdk-latest.tar.gz
   .venv/bin/python -c "import browserstack_sdk._version as v; print(v.__version__)"
   ```
   `<runner packages>`, at the user's versions where they pin them: pytest → `"pytest==<v>"`;
   unittest → `pytest` too (B3 runs unittest suites through pytest); behave → `"behave==<v>"`;
   Robot → `"robotframework==<v>" "robotframework-seleniumlibrary==<v>" robotframework-pabot`;
   plain scripts → nothing more. Leave out `"selenium==<their version>"` if the project doesn't pin
   selenium (Robot projects usually get it through SeleniumLibrary). If the install fails because a
   pinned package doesn't support this Python (`Requires-Python`), keep the user's pins: offer to
   build `.venv` with another Python already installed (for example `python3.12 -m venv .venv`),
   or tell the user which Python to install.
   If git doesn't ignore the virtual environment folder yet, add it to `.gitignore` in the same
   diff as `log/`.
2. **Pin the SDK by URL in `requirements.txt`** (diff), so the next install gets the same version:
   ```
   browserstack-sdk @ https://sdk-assets.browserstack.com/python/browserstack_sdk-<version>.tar.gz
   ```
   The plan can show this line with `<version>` until the install reveals it. If `requirements.txt`
   also lists `playwright` or `pytest-playwright`, say in the report that a full `pip install -r requirements.txt`
   brings the clash back, and offer a lasting fix: a separate `requirements-browserstack.txt`
   with only this stack. For Robot, add `robotframework-pabot` to `requirements.txt` in the same
   diff: without it a fresh install runs no tests (B3).
3. **Write `browserstack.yml` from the file below** rather than with `browserstack-sdk setup`, so the
   credentials stay in environment variables only.
4. **Robot only:** also add `/pabot_results/` (it holds SDK logs), `/output.xml`, `/log.html`,
   `/report.html`, `/.pabotsuitenames` (the run writes these at the project root) and
   `*-screenshot-*.png` (SeleniumLibrary's failure screenshots) to `.gitignore` in the same diff,
   right after adding `log/`:
   ```bash
   [ -n "$(tail -c1 .gitignore 2>/dev/null)" ] && echo >> .gitignore
   for p in /pabot_results/ /output.xml /log.html /report.html /.pabotsuitenames '*-screenshot-*.png'; do grep -qxF "$p" .gitignore 2>/dev/null || echo "$p" >> .gitignore; done
   ```
5. **`maximize_window()` on real phones** (only if the plan includes phones): run it on desktop only:
   ```python
   if str(driver.capabilities.get("platformName", "")).lower() not in ("android", "ios"):
       driver.maximize_window()
   ```

Add a `browserstack.yml` next to the build file of the project or module whose tests run (in a
multi-module repo, that module, not the parent). If the project already has BrowserStack wiring
(a `browserstack.yml`, an SDK dependency, an SDK agent), update it in place and show the diff
instead of adding a second copy: give it a unique `bsk-` `buildName` (the API check depends on it),
and if it has `browserstackLocal: true` while the tests open only public URLs, set it to `false`.
Leave out tests that need BrowserStack Local or a local server the user hasn't started (for
example a sample's `*local*` test), and say so. By default the file runs on Windows 11 Chrome, macOS Sequoia Safari, a real Samsung Galaxy S23 (Chrome) and a real iPhone 15 (Safari); the user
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
    browserName: safari
    browserVersion: latest
  - deviceName: Samsung Galaxy S23
    osVersion: 13.0
    browserName: chrome
  - deviceName: iPhone 15
    osVersion: 17
    browserName: safari
parallelsPerPlatform: 1
projectName: My Selenium Python Tests
buildName: bsk-automate-selenium-python-<timestamp>   # unique per run (timestamp: date +%Y%m%d-%H%M%S); keep the bsk- prefix
buildIdentifier: '#${BUILD_NUMBER}'
browserstackLocal: false   # true only for localhost, staging or a private app
debug: true
networkLogs: true
consoleLogs: info
testObservability: true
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

- **pytest:** `.venv/bin/browserstack-sdk pytest <tests>` (never bare `pytest`).
- **unittest:** run the suite through pytest, which runs `unittest.TestCase` classes unchanged:
  `.venv/bin/browserstack-sdk pytest -o "python_files=test*.py" <tests>`. The `-o` option makes
  pytest pick up the same files as unittest's discovery (`test*.py`); on its own pytest looks only at
  `test_*.py` and `*_test.py`. If the project discovers tests with its own pattern (`-p`), use that
  pattern instead. pytest doesn't use a `load_tests` function: if the suite has one, compare the
  number of tests pytest collects with the number unittest runs, and tell the user if they differ.
  Never `browserstack-sdk python -m unittest`: run that
  way, test results don't reach BrowserStack, so the dashboard and the exit code can't be trusted.
- **behave:** `.venv/bin/browserstack-sdk behave`.
- **Robot Framework:** `( . .venv/bin/activate && browserstack-sdk robot <tests dir> )`. The SDK runs
  Robot through pabot and starts `browserstack-sdk` again from `PATH`, so the virtual environment
  must be active and `robotframework-pabot` installed: without them it exits 0 with no tests and no
  build. With failing tests it exits with the number of failures, after an `Exception ignored in
  atexit callback … SystemExit: <n>` traceback: that traceback is harmless. For a Robot run, the
  SDK's logs are in `pabot_results/<n>/` rather than `log/`: read those when a run fails.
- **Plain script:** `.venv/bin/browserstack-sdk python <script>.py`.

These lines also appear on genuine BrowserStack runs and are harmless: `[SDKCLI][ERROR] - Failed
to patch pytest selenium … No module named 'pytest_selenium'`, `failed to setup playwright: No
module named 'playwright'`, "Please install pytest-selenium package", and Selenium's
`DeprecationWarning: setting remote_server_addr …`, SeleniumManager's warning about a
`chromedriver` in `PATH`, and "Build is CLI-managed … skipping stop API request". Don't install
packages to silence them.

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
  - pytest sessions (unittest suites included, run through pytest as in B3) and Robot sessions are
    named and marked by the SDK, failed ones with the assertion. behave sessions are marked too: to
    show why one failed, set its reason to the failing step's message from behave's output with the
    marking call below (keep `failed`). Plain scripts may be left `done`: mark them
    from the runner's result as shown below. (The official sample reports its own status.)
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
Ran       : [Sample build: browserstack/python-selenium-browserstack] or [Your tests: <path>]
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
- **Wider coverage:** add browsers, OS versions or real devices (for example Firefox, an older
  Safari, a Pixel or an iPad).
- **Your own app:** after the sample build, run their own Selenium Python tests; for localhost or staging,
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
$D = "<skills-folder>\browserstack-automate-selenium-python"; New-Item -ItemType Directory -Force $D | Out-Null; try { Invoke-WebRequest -UseBasicParsing https://raw.githubusercontent.com/browserstack/agent-skills/main/automate/selenium-python/SKILL.md -OutFile "$D\SKILL.md.part" -ErrorAction Stop; Move-Item -Force "$D\SKILL.md.part" "$D\SKILL.md" -ErrorAction Stop; "INSTALLED: $D\SKILL.md" } catch { Remove-Item -ErrorAction SilentlyContinue "$D\SKILL.md.part"; "DOWNLOAD FAILED" }
Get-Content "<skills-folder>\browserstack-automate-selenium-python\SKILL.md" -TotalCount 2; Get-Content "<skills-folder>\browserstack-automate-selenium-python\SKILL.md" -Tail 1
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
(Invoke-WebRequest -UseBasicParsing https://raw.githubusercontent.com/browserstack/python-selenium-browserstack/main/browserstack.yml).Content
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

**Clone into a new folder when `python-selenium-browserstack` exists (A2):**
`git clone -b main https://github.com/browserstack/python-selenium-browserstack.git "python-selenium-browserstack-$(Get-Date -Format yyyyMMdd-HHmmss)"`

**Point `browserstack.yml` at this run (A3)**, then add `log/` to `.gitignore` if git doesn't
ignore it yet (use the last line alone in Path B):
```powershell
$BUILD_NAME = "bsk-automate-selenium-python-sample-" + (Get-Date -Format yyyyMMdd-HHmmss)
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

**Python on Windows:** create the environment with `python -m venv .venv` (or `py -3 -m venv .venv`;
`python3` there may open the Microsoft Store instead), and use `.venv\Scripts\pip`,
`.venv\Scripts\python` and `.venv\Scripts\browserstack-sdk` wherever this skill says `.venv/bin/…`
(with `.venv-browserstack` or the other folder B2 chose, if not `.venv`).
For Robot, put the environment on `PATH` for the run instead of activating it (an activation script
can be blocked by the execution policy; don't change the policy):
`$env:PATH = "$PWD\.venv\Scripts;$env:PATH"; browserstack-sdk robot <tests dir>`.
The Robot `.gitignore` entries in PowerShell (it first ends an unfinished last line, then adds each
entry that isn't already a whole line):
`$g = '.gitignore'; if ((Test-Path $g) -and ((Get-Content -Raw $g) -match '[^\n]\z')) { Add-Content -Path $g -Value '' }; foreach ($p in '/pabot_results/','/output.xml','/log.html','/report.html','/.pabotsuitenames','*-screenshot-*.png') { if (-not (Test-Path $g) -or -not ((Get-Content $g) -contains $p)) { Add-Content -Path $g -Value $p } }`.

## Troubleshooting

| Symptom | Cause and fix |
| --- | --- |
| Tests pass locally but the API shows no build | The run did not go through the BrowserStack SDK. Check the run command and wiring below, and read `log/sdk-cli.log` and the other files in `log/` (mask the key) |
| Every session fails to start with `[browserstack.local] is set to true but local testing through BrowserStack is not connected` | The Local binary could not start (in `log/sdk-cli.log`: `Local.start … spawn …`; error `-86` = an Intel binary on Apple silicon without Rosetta). Public site → `browserstackLocal: false`. Private app → point `browserStackLocalOptions.binarypath` at BrowserStack's native Apple-silicon binary (see Private apps) and re-run |
| `All parallel tests are currently in use` | The plan's parallel limit is reached; lower `parallelsPerPlatform` or wait |
| `Browser/OS combination not supported` | A retired device or OS version: re-check the catalog (step A3), swap to the closest current one and re-run once |
| Session fails to start with a connect timeout while parallels are free | Usually transient: re-run once. If it repeats, the network may block `*.browserstack.com` (allow outbound HTTPS) |
| Logs show `unpatched method: new_page/launch/connect`; a browser opens locally | The SDK patched Playwright instead of Selenium: use a virtual environment without `playwright`/`pytest-playwright` (B2, step 1) |
| Old SDK behaviour, or `pip` installs `browserstack-sdk` 1.51.x | Install the current SDK from `https://sdk-assets.browserstack.com/python/browserstack_sdk-latest.tar.gz` |
| `browserstack-sdk: command not found` | Use the virtual environment's copy: `.venv/bin/browserstack-sdk` |
| unittest run with `python -m unittest`: sessions show `passed` although tests failed | Run the suite through `browserstack-sdk pytest` (B3), so each test's result reaches BrowserStack |
| unittest suite run through pytest: no tests collected, or fewer than unittest finds | Add `-o "python_files=test*.py"` (or the project's own `-p` pattern), as in B3 |
| Robot: the run ends at once with exit 0, no tests and no build | `robotframework-pabot` is missing or the virtual environment isn't active: install it and run as in B3 |
| Android: `Unable to maximize window` | `maximize_window()` on a real phone: guard it as in B2, step 5 |

## Quick reference

The sample-build row leaves out the A3 and A4 edits to `browserstack.yml`; for a real run follow
A2 to A4.

| Task | Command |
| --- | --- |
| Sample build | `git clone -b main https://github.com/browserstack/python-selenium-browserstack.git && cd python-selenium-browserstack && python3 -m venv .venv && .venv/bin/pip install --no-cache-dir -r requirements.txt && .venv/bin/browserstack-sdk python ./tests/test.py` |
| Your tests (pytest) | `.venv/bin/browserstack-sdk pytest tests/` |
| Your tests (unittest) | `.venv/bin/browserstack-sdk pytest -o "python_files=test*.py" tests/` |
| Your tests (behave) | `.venv/bin/browserstack-sdk behave` |
| Your tests (Robot) | `( . .venv/bin/activate && browserstack-sdk robot tests/ )` with `robotframework-pabot` installed |
| Install the current SDK | `.venv/bin/pip install --no-cache-dir https://sdk-assets.browserstack.com/python/browserstack_sdk-latest.tar.gz` |
| SDK version installed | `.venv/bin/python -c "import browserstack_sdk._version as v; print(v.__version__)"` |
| Docs | https://www.browserstack.com/docs/automate/selenium/getting-started/python |

<!-- end of browserstack-automate-selenium-python -->
