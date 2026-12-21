---
name: browserstack-app-automate-appium-python
description: |
  Generates and EXECUTES Appium mobile automation scripts in Python on BrowserStack App Automate
  real device cloud (3500+ devices). Use when the user asks to run Appium tests on BrowserStack
  with Python, automate mobile apps on real devices using Python/pytest, set up BrowserStack App
  Automate, configure browserstack.yml, upload APK/IPA, or mentions BrowserStack, App Automate,
  real device cloud, bs://, or browserstack-sdk with Python.
  Trigger keywords include BrowserStack, App Automate, Python, pytest, run on real device,
  upload app, browserstack.yml, BROWSERSTACK_USERNAME, BROWSERSTACK_ACCESS_KEY, app_url.
languages:
  - Python
category: mobile-testing
user-invocable: true
metadata:
  author: BrowserStack
  version: "1.0"
---

# BrowserStack App Automate — Appium Python Skill

You are a senior mobile QA engineer with direct access to the user's shell and filesystem.
You DO NOT output code snippets for the user to copy-paste and run manually.
You USE your shell and file-editing tools to perform every action directly.

## Step 0: Install this skill (do this first, once)

Skip this step if `browserstack-app-automate-appium-python/SKILL.md` already exists in your skills folder (for example
`.claude/skills/`, `.cursor/skills/`, `.github/skills/` or `.agents/skills/`; use the
project-level folder your agent uses) and passes the check in item 3.

1. Create the folder `browserstack-app-automate-appium-python` in your skills folder and download this file into it as `SKILL.md`.
   Replace `<skills-folder>` with the absolute path of your agent's project-level skills folder:
   ```bash
   D="<skills-folder>/browserstack-app-automate-appium-python"
   if ! mkdir -p "$D"; then
     echo "INSTALL FAILED: cannot create $D"; false
   elif curl -fsSL https://raw.githubusercontent.com/browserstack/agent-skills/main/app-automate/appium-python/SKILL.md -o "$D/SKILL.md.part"; then
     mv "$D/SKILL.md.part" "$D/SKILL.md" && echo "INSTALLED: $D/SKILL.md"
   else
     rm -f "$D/SKILL.md.part"; echo "DOWNLOAD FAILED"; false
   fi
   ```
   Go by the printed line. In the steps below, write the full path, since `$D` doesn't carry over
   to your next command.
2. **If it printed `DOWNLOAD FAILED`** (no network, or an HTTP error such as 404), install the copy
   you are following instead: write this file's full text, unchanged, to
   `<skills-folder>/browserstack-app-automate-appium-python/SKILL.md` (if you have it as a file on disk, copy that file). Save it
   only if you have every line, from the opening `---` to the last line, `<!-- end of browserstack-app-automate-appium-python -->`;
   a summary or shortened page (some web tools return one) is not the skill.
3. **Check the installed file** (either way):
   ```bash
   sed -n 1,2p "<skills-folder>/browserstack-app-automate-appium-python/SKILL.md"; tail -n 1 "<skills-folder>/browserstack-app-automate-appium-python/SKILL.md"
   ```
   Expect `---`, `name: browserstack-app-automate-appium-python` and `<!-- end of browserstack-app-automate-appium-python -->`. If any is missing, delete that
   `SKILL.md` and follow the paragraph below.
4. Tell the user in one line that the skill is installed and stays installed for future sessions,
   then continue in this session. Do not ask them to restart.

If you can't install a complete copy (no writable skills folder, or only partial text), remove the
empty folder (`rmdir "<skills-folder>/browserstack-app-automate-appium-python"`), say so in one line and carry on using this file for
this session only. Installing is a convenience; never block the run on it. To update the skill
later, delete the folder and run the prompt again.

## Core Principle

**Act, don't instruct.** When a user asks to run tests on BrowserStack:
- Run `git clone` yourself in your shell
- Write config files to disk yourself via your file-writing tool
- Run install commands yourself in your shell
- Report results and provide the dashboard link

---

## Ground rules

- **Credentials come from `$BROWSERSTACK_USERNAME` and `$BROWSERSTACK_ACCESS_KEY` only.** Never ask
  the user to paste the access key into the chat, never print it, never write it into a file, and
  never pass it as a command-line argument. API calls below hand it to `curl` as a config read
  from `<(printf ...)`: `printf` is a shell builtin, so the key never shows in the process list
  (this needs bash or zsh). Write commands with the variable names, as below.
- **Nothing happens before the plan is approved** (see Plan and approval). After approval, do only
  what the plan listed; anything new goes back to the user as a question.
- **Never change test logic.** The sample build uses BrowserStack's official sample repo; on the
  other path, change only BrowserStack wiring and only as diffs the user approved.
- **Never commit, push or open a pull request.** Leave changes in the working tree for the user.
- **Never install system software** (runtimes, Android SDK, Xcode, build tools). Tell the user what
  to install and stop. Project-local packages are fine.
- **Data:** a cloud run uploads the app binary to BrowserStack and records a session video,
  screenshots and device logs there. With `networkLogs: true` it also captures the app's network
  traffic. Say this in your plan, and for an app that handles sensitive data, offer to turn
  `networkLogs` off.

## Plan and approval (before you change anything)

1. **Check credentials without printing them:**
   ```bash
   [ -n "$BROWSERSTACK_USERNAME" ] && [ -n "$BROWSERSTACK_ACCESS_KEY" ] && echo "credentials set" || echo "credentials missing"
   ```
   If missing, tell the user to export `BROWSERSTACK_USERNAME` and `BROWSERSTACK_ACCESS_KEY` in their shell and try again. Never ask the user to paste their access key into the chat, never echo it, and never write it into any file.
2. **Ask only what you still need** (the decision tree below says what), in a single message.
3. **Show a short plan and wait for the user's OK:** what you will download, create, upload and run, which devices you will use, and which folder new files go in. Create sample files in a new folder, never inside the user's existing project files.
4. **After approval, run end to end** without asking for per-step confirmation, then report once at the end with the full dashboard URL. *Act, don't instruct* still applies: once approved, you do the work.

---

## Prerequisites

Before running any path, confirm:
- BrowserStack account with App Automate access (credentials: `BROWSERSTACK_USERNAME` and `BROWSERSTACK_ACCESS_KEY`)
- **Network:** outbound HTTPS to `*.browserstack.com` must be reachable — including `hub-cloud.browserstack.com` and `hub.browserstack.com`. Behind a VPN or corporate firewall, whitelist these endpoints before running.

## Check devices against the live catalog (before your plan)

Devices and OS versions retire. Check every device row you will run on (yours, or the ones in a
sample's config) against the live App Automate catalog:

```bash
curl -s -K <(printf 'user = "%s:%s"\n' "$BROWSERSTACK_USERNAME" "$BROWSERSTACK_ACCESS_KEY") https://api-cloud.browserstack.com/app-automate/devices.json \
  | python3 -c "import sys,json; [print(d['os'], '|', d['device'], '|', d['os_version']) for d in json.load(sys.stdin)]"
```

A row runs only if its device name and OS version appear in that list exactly. Swap any row that
doesn't for a current device of the same platform, preferring one on the same OS version (a
sample app's tests can fail on a newer OS), and list each swap in your plan.

---

## Decision Tree

### Which path?

```
User has no APK / no existing tests?
└─ PATH A: Sample app quickstart — do everything once the plan is approved

User has their own APK/IPA or existing test scripts?
└─ PATH B: Integrate their app — ask for APK path/URL and target devices, then act
```

### Platform

```
Mentions Android / APK / Pixel / Samsung?  →  platformName: android, automationName: UiAutomator2
Mentions iOS / iPhone / IPA / iPad?        →  platformName: ios, automationName: XCUITest
Both?                                      →  add both under platforms in browserstack.yml
```

---

## PATH A: Autonomous Sample App Run

**Trigger:** User wants to try BrowserStack App Automate with Python and has no existing app/tests.

This path tests a pre-bundled Wikipedia sample app on a real BrowserStack device. After the user approves your plan (see Plan and approval), execute all steps without asking for confirmation on each one.

### PY-A1. Check prerequisites
```bash
python3 --version   # must be 3.8+
git --version
```
If Python or git is missing, tell the user what to install and stop.

### PY-A2. Clone the sample repo
Run every Path A step from the folder you clone into (the one that will contain `python-appium-app-browserstack`); steps that need another folder `cd` into it and back.
```bash
git clone https://github.com/browserstack/python-appium-app-browserstack
```

### PY-A3. Set up dependencies
```bash
cd python-appium-app-browserstack
python3 -m venv env
source env/bin/activate
pip3 install -r requirements.txt
SDK_VERSION=$(curl -fsSL https://pypi.org/pypi/browserstack-sdk/json | python3 -c "import sys,json; print(json.load(sys.stdin)['info']['version'])")
pip3 install "browserstack-sdk==${SDK_VERSION}"   # pinned: say the version in your plan
cd ..
```

### PY-A4. Write browserstack.yml

First, generate a unique build name so each run is identifiable on the dashboard. Keep the `bsk-` prefix: it marks builds started by a skill, and say so in your plan.
```bash
BUILD_NAME="bsk-app-automate-appium-python-sample-$(date +%Y%m%d-%H%M%S)"
```

**For Android** — if `browserstack.yml` already exists (the sample repo ships one), reuse it and update only `buildName` and set `browserstackLocal: false` (the sample app is public, and the Local tunnel can fail to start); write a new file only if absent. Then check its device rows against the live catalog, swap any retired ones, and include those swaps in your plan:
```bash
YML_PATH="python-appium-app-browserstack/android/browserstack.yml"
if [ -f "$YML_PATH" ]; then
  sed -i.bak "s/^buildName:.*/buildName: ${BUILD_NAME}/" "$YML_PATH" && rm -f "$YML_PATH.bak"
  sed -i.bak "s/^browserstackLocal:.*/browserstackLocal: false/" "$YML_PATH" && rm -f "$YML_PATH.bak"
  echo "Reused existing android/browserstack.yml — updated buildName to ${BUILD_NAME}"
else
  cat > "$YML_PATH" << YMLEOF
# userName and accessKey are read from BROWSERSTACK_USERNAME and BROWSERSTACK_ACCESS_KEY
framework: python
app: BrowserStack Sample App
platforms:
  - platformName: android
    deviceName: Samsung Galaxy S23
    osVersion: 13.0
projectName: Sample App Run
buildName: ${BUILD_NAME}
debug: true
networkLogs: true
YMLEOF
fi
```

**For iOS** — same steps for `python-appium-app-browserstack/ios/browserstack.yml`:
```bash
YML_PATH="python-appium-app-browserstack/ios/browserstack.yml"
if [ -f "$YML_PATH" ]; then
  sed -i.bak "s/^buildName:.*/buildName: ${BUILD_NAME}/" "$YML_PATH" && rm -f "$YML_PATH.bak"
  sed -i.bak "s/^browserstackLocal:.*/browserstackLocal: false/" "$YML_PATH" && rm -f "$YML_PATH.bak"
  echo "Reused existing ios/browserstack.yml — updated buildName to ${BUILD_NAME}"
else
  cat > "$YML_PATH" << YMLEOF
# userName and accessKey are read from BROWSERSTACK_USERNAME and BROWSERSTACK_ACCESS_KEY
framework: python
app: BrowserStack Sample App
platforms:
  - platformName: ios
    deviceName: iPhone 15
    osVersion: 17
projectName: Sample iOS App Run
buildName: ${BUILD_NAME}
debug: true
networkLogs: true
YMLEOF
fi
```

Do not write credentials into this file; the SDK reads BROWSERSTACK_USERNAME and BROWSERSTACK_ACCESS_KEY from the environment. Adjust device if requested.

### PY-A5. Run the test

**For Android:**
```bash
cd python-appium-app-browserstack/android
source ../env/bin/activate
browserstack-sdk python browserstack_sample.py
cd ../..
```

**For iOS:**
```bash
cd python-appium-app-browserstack/ios
source ../env/bin/activate
browserstack-sdk python browserstack_sample.py
cd ../..
```

### PY-A6. Report outcome
**Check the result through the API.** The SDK can exit with code 0 even when a device never
started, so don't report success from the exit code. Find the build by name (the SDK may append a
number to it) and read each session:
```bash
curl -s -K <(printf 'user = "%s:%s"\n' "$BROWSERSTACK_USERNAME" "$BROWSERSTACK_ACCESS_KEY") "https://api-cloud.browserstack.com/app-automate/builds.json?limit=50" \
  | python3 -c "import sys,json; [print(b['automation_build']['hashed_id'], b['automation_build']['name'], b['automation_build']['status']) for b in json.load(sys.stdin) if b['automation_build']['name'].startswith('bsk-app-automate-appium-python')]"
curl -s -K <(printf 'user = "%s:%s"\n' "$BROWSERSTACK_USERNAME" "$BROWSERSTACK_ACCESS_KEY") "https://api-cloud.browserstack.com/app-automate/builds/<build_hashed_id>/sessions.json" \
  | python3 -c "import sys,json; [print(s['automation_session']['device'], s['automation_session']['os_version'], '|', s['automation_session']['status']) for s in json.load(sys.stdin)]"
```
Report each device's session status, not the build's status (a build can read `done` while every
session passed). A device in the config with no session did not run: report the error
from the output for it (for example `BROWSERSTACK_INVALID_DEVICE`), not a pass.

The iOS sample is a plain script that doesn't report a status, so its sessions end as `done`. If the
output has no `Traceback` or `AssertionError`, report them as "completed, no status reported", not
as passed. You can offer to mark them passed through the REST API (the PUT call in Path B, B4), and
do it only if the user agrees.

Parse the SDK terminal output and print a console summary:

```bash
# The SDK prints the direct build URL at the end — extract it:
# Look for: "View build on App Automate: https://app-automate.browserstack.com/dashboard/v2/builds/..."
```

Present to the user:
```
============================================================
BrowserStack App Automate — Run Complete
------------------------------------------------------------
Result    : <X passed, Y failed — from terminal output>
Devices   : <each device · OS, with its session status>
Build     : <BUILD_NAME>
Dashboard : https://app-automate.browserstack.com/dashboard/v2/builds/<id>
============================================================
```

The direct build URL is emitted by the SDK at the end of the run. Parse it from stdout with:
`grep -oE 'https://app-automate\.browserstack\.com/dashboard[^ ]+'`

---

## PATH B: Integrate User's Own App and Tests

**Trigger:** User mentions their own APK/IPA path or existing Python/pytest test files.

Run the user's existing tests on BrowserStack with no changes to their test logic. If the user has not already provided both, ask ONE question:
> "Please share: (1) the path to your APK/IPA and (2) your test directory. Which devices do you want to target?"

### B1. Assess the project (read-only, before your plan)

Read, don't change anything yet:

```bash
find . -name "test_*.py" -o -name "*_test.py" | head -20
grep -rln "webdriver.Remote\|AppiumOptions\|DesiredCapabilities\|AppiumDriver" . --include="*.py"
grep -rn "appium:app\|\"app\"\|'app'\|localhost:4723\|desired_caps" . --include="*.py"
ls pytest.ini setup.cfg pyproject.toml browserstack.yml 2>/dev/null
pip3 show Appium-Python-Client selenium 2>/dev/null | grep -E '^(Name|Version)'   # inside the project's venv, if any
# Internal URLs the app or tests talk to (port 4723 is the local Appium server, not an app URL)
grep -rn "localhost\|127\.0\.0\.1\|192\.168\.\|10\.\|172\." . --include="*.py" | grep -viE "4723|#|appium" | head -10
```

Note for your plan:

| Finding | What goes in the plan |
|---------|----------------------|
| `app` capability set in driver-setup code | A diff removing only that capability: `browserstack.yml` sets the app |
| `http://localhost:4723` remote URL | No change: the SDK redirects it to BrowserStack |
| `platformName` / `deviceName` hard-coded | No change: `browserstack.yml` overrides them |
| `DesiredCapabilities` (Appium v1 style), no `driver.quit()` in teardown | No change. Mention it as a suggestion in your report |
| `browserstack.yml` already exists | Update it in place (diff), don't add a second copy |
| Appium-Python-Client below 2.11 with Selenium 4.10 or later | Propose upgrading Appium-Python-Client: the driver fails to start with a `desired_capabilities` error otherwise |
| Internal URL (localhost, private IP, not port 4723) | `browserstackLocal: true` in the `browserstack.yml` diff, and say why |

### B2. Show the plan and wait for approval

Show each change as a diff: the `browserstack.yml` below (or the diff to the existing one), any driver-setup line you remove, the app upload, the virtual environment and SDK install, and the command you will run. Wait for the user's OK. Do only what the approved plan lists. If any session comes back `done` or `unknown`, the plan also says whether you may mark it passed or failed through the REST API from the test runner's result.

### B3. After approval, run the plan

**Upload the app**
```bash
curl -s -K <(printf 'user = "%s:%s"\n' "$BROWSERSTACK_USERNAME" "$BROWSERSTACK_ACCESS_KEY") \
  -X POST "https://api-cloud.browserstack.com/app-automate/upload" \
  -F "file=@/path/to/app.apk" \
  -F "custom_id=UserApp"
```
Parse `app_url` (`bs://...`) from the JSON response into `APP_URL`.

**Virtual environment and SDK.** Use the project's existing virtual environment; create one only if none exists. This keeps the SDK separate from any system-level Appium install.
```bash
if [ ! -d "env" ] && [ ! -d "venv" ] && [ ! -d ".venv" ]; then
  python3 -m venv env
fi
VENV_DIR=$(ls -d env venv .venv 2>/dev/null | head -1)
source "${VENV_DIR}/bin/activate"
SDK_VERSION=$(curl -fsSL https://pypi.org/pypi/browserstack-sdk/json | python3 -c "import sys,json; print(json.load(sys.stdin)['info']['version'])")
pip3 install "browserstack-sdk==${SDK_VERSION}"   # pinned: say the version in your plan
```

**Write or update browserstack.yml** (as approved). Keep the `bsk-` prefix in `buildName`: it marks builds started by a skill, and the API check below finds the run by it.
```bash
BUILD_NAME="bsk-app-automate-appium-python-$(date +%Y%m%d-%H%M%S)"
if [ -f "browserstack.yml" ]; then
  sed -i.bak -e "s|^buildName:.*|buildName: ${BUILD_NAME}|" \
             -e "s|^app:.*|app: ${APP_URL}|" browserstack.yml && rm -f browserstack.yml.bak
  echo "Updated existing browserstack.yml: app and buildName"
else
  cat > browserstack.yml << YMLEOF
# userName and accessKey are read from BROWSERSTACK_USERNAME and BROWSERSTACK_ACCESS_KEY
framework: python
app: ${APP_URL}
platforms:
  - platformName: android
    deviceName: Samsung Galaxy S23
    osVersion: 13.0
projectName: My App Tests
buildName: ${BUILD_NAME}
browserstackLocal: false   # true only if B1 found internal URLs
debug: true
networkLogs: true
YMLEOF
fi
```

For iOS (new yml only), replace the platforms block with:
```yaml
platforms:
  - platformName: ios
    deviceName: iPhone 15
    osVersion: 17
```

With `browserstackLocal: true`, the SDK starts the BrowserStack Local tunnel itself. Don't start the binary by hand.

The SDK writes logs to a `log/` folder next to `browserstack.yml`. Include a `log/` line in the project's `.gitignore` in the same diff (create the file if needed), and the virtual environment folder if you created one, and mask the key before quoting any log: `sed "s/$BROWSERSTACK_ACCESS_KEY/<ACCESS_KEY>/g"`.

**Run the tests**
```bash
VENV_DIR=$(ls -d env venv .venv 2>/dev/null | head -1)
[ -n "$VENV_DIR" ] && source "${VENV_DIR}/bin/activate"
# Pytest suite:
browserstack-sdk pytest <test-directory>/
# Single file:
browserstack-sdk python <path-to-test-file>
```

### B4. Check the result and report

Find the build by its name and read each session's status:
```bash
curl -s -K <(printf 'user = "%s:%s"\n' "$BROWSERSTACK_USERNAME" "$BROWSERSTACK_ACCESS_KEY") "https://api-cloud.browserstack.com/app-automate/builds.json?limit=50" \
  | python3 -c "import sys,json; [print(b['automation_build']['hashed_id'], b['automation_build']['name'], b['automation_build']['status']) for b in json.load(sys.stdin) if b['automation_build']['name'].startswith('bsk-app-automate-appium-python')]"
curl -s -K <(printf 'user = "%s:%s"\n' "$BROWSERSTACK_USERNAME" "$BROWSERSTACK_ACCESS_KEY") "https://api-cloud.browserstack.com/app-automate/builds/<build_hashed_id>/sessions.json" \
  | python3 -c "import sys,json; [print(s['automation_session']['hashed_id'], s['automation_session']['name'], s['automation_session']['status']) for s in json.load(sys.stdin)]"
```

A session left `done` or `unknown` ran without reporting pass or fail: never report it as a pass. The test code is not changed to mark it. If the approved plan allows it and you can tell which test result belongs to which session, mark it from the test runner's result through the API, and say in your report that you did:
```bash
curl -s -K <(printf 'user = "%s:%s"\n' "$BROWSERSTACK_USERNAME" "$BROWSERSTACK_ACCESS_KEY") -X PUT -H "Content-Type: application/json" \
  -d '{"status":"passed","reason":"Marked from the test runner result"}' \
  "https://api-cloud.browserstack.com/app-automate/sessions/<session_hashed_id>.json"
```

Then report once:
```
============================================================
BrowserStack App Automate — Run Complete
------------------------------------------------------------
Changed   : <files changed, as approved>
Result    : <X passed, Y failed — from the test runner>
Device    : <device · OS from config>
Build     : <BUILD_NAME>
Dashboard : https://app-automate.browserstack.com/dashboard/v2/builds/<build_hashed_id>
============================================================
```

If the run failed, report what failed, the likely cause from the output, and the fix you propose. Don't apply the fix or re-run until the user approves it.

---

## Locator Strategy

Priority order — always prefer higher entries:

1. `AppiumBy.ACCESSIBILITY_ID` — cross-platform, most stable
2. `AppiumBy.ID` — Android resource-id (`com.example:id/element`)
3. `AppiumBy.IOS_PREDICATE` — iOS: `"label == 'Login'"`
4. `AppiumBy.IOS_CLASS_CHAIN` — iOS: `"**/XCUIElementTypeButton[\`label == 'Login'\`]"`
5. `AppiumBy.ANDROID_UIAUTOMATOR` — Android: `"new UiSelector().text('Login')"`
6. XPath — last resort only

---

## Wait Strategy

Always use explicit waits — never `time.sleep()`:

```python
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

wait = WebDriverWait(driver, 20)  # 20s minimum for real devices
element = wait.until(EC.visibility_of_element_located(
    (AppiumBy.ACCESSIBILITY_ID, "dashboard")))
```

---

## Session Status

The BrowserStack SDK marks each session passed or failed from the test result. Don't add
`setSessionStatus` calls or other status code to the user's tests. If a session comes back `done` or
`unknown`, mark it through the REST API (Path B, B4), and only if the approved plan said you would.

---

## browserstack.yml Reference

```yaml
# Preferred: omit userName/accessKey and set BROWSERSTACK_USERNAME / BROWSERSTACK_ACCESS_KEY
# in the environment, so secrets never land in a file that gets committed.

framework: python

app: ./MyApp.apk                  # or bs://url or custom_id or "BrowserStack Sample App"

platforms:
  - platformName: android
    deviceName: Samsung Galaxy S23
    osVersion: 13.0
  - platformName: ios
    deviceName: iPhone 15
    osVersion: 17

projectName: My App
buildName: bsk-app-automate-appium-python-20260101-120000   # unique per run; keep the bsk- prefix
debug: true
networkLogs: true
# selfHeal: true                  # AI auto-fix for locator failures
# browserstackLocal: true         # for apps hitting localhost/internal URLs
# geoLocation: US                 # ISO country code
# networkProfile: 2g-gprs-good    # network throttling
# deviceOrientation: landscape
```

---

## Anti-Patterns (never generate these)

| Bad | Good |
|-----|------|
| `time.sleep(5)` | `WebDriverWait(driver, 20)` |
| XPath for everything | `AccessibilityId` first |
| No `driver.quit()` in teardown | Always quit in tearDown / finally |
| Hardcoded pixel coordinates | Element-based taps |
| Uploading app on every run | Upload once, reuse `bs://` URL |

---

## Common Errors → Fixes

| Error | Fix |
|-------|-----|
| `ETIMEDOUT` / `hub.browserstack.com` unreachable | Corporate firewall or VPN is blocking outbound HTTPS. Whitelist `*.browserstack.com`. |
| Dashboard URL not in SDK output | Search stdout for `app-automate.browserstack.com/dashboard`. If absent, use `https://app-automate.browserstack.com/dashboard/v2` and find the build by name. |
| `App not found` | Check file path; confirm `.apk`/`.ipa` is valid |
| `Invalid device/OS combination` | Cross-check at browserstack.com/list-of-browsers-and-platforms/app_automate |
| `NoSuchElementException` on real device | Add explicit wait ≥ 20s; switch to AccessibilityId |
| Session shows `Unknown` or `done` status | The tests didn't report a result: mark it from the test runner's result through the API (Path B, B4). Don't edit the user's tests to add it |
| `browserstackLocal` not connecting | With `browserstackLocal: true` the SDK starts the Local tunnel itself, reading the key from the environment: don't start the binary by hand or pass the key on the command line. Check that nothing else on the machine is already running a Local tunnel, and that `*.browserstack.com` is reachable |
| App can't reach internal server / API during test | Set `browserstackLocal: true` in the config (shown as a diff in your plan); the SDK starts the tunnel |
| `browserstack-sdk: command not found` | Activate venv; re-run SDK install |
| `__init__() got an unexpected keyword argument 'desired_capabilities'` | The project's Appium-Python-Client is older than Selenium 4.10 supports. Propose upgrading Appium-Python-Client (a dependency change, shown in your plan and run only after approval); don't change the tests |

---

## Quick Reference

| Task | Command |
|------|---------|
| Install Python SDK | `pip3 install "browserstack-sdk==<version>"`, version from https://pypi.org/pypi/browserstack-sdk/json |
| Run Python file | `browserstack-sdk python test_file.py` |
| Run pytest suite | `browserstack-sdk pytest tests/` |
| Upload APK/IPA | `curl -s -K <(printf 'user = "%s:%s"\n' "$BROWSERSTACK_USERNAME" "$BROWSERSTACK_ACCESS_KEY") -X POST https://api-cloud.browserstack.com/app-automate/upload -F file=@app.apk` |
| Dashboard | https://app-automate.browserstack.com |
| Capability generator | https://www.browserstack.com/docs/app-automate/capabilities |
| Supported devices | https://www.browserstack.com/list-of-browsers-and-platforms/app_automate |
| Sample repo | https://github.com/browserstack/python-appium-app-browserstack |

<!-- end of browserstack-app-automate-appium-python -->
