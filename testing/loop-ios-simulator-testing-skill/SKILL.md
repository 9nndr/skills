---
name: ios-simulator-testing
description: Drive an iOS/iPadOS app in a headless simulator from the command line so an agent can build it, run XCUITests, screenshot screens, and read the results. Use when asked to run, test, screenshot, or verify an iOS app; to set up UI tests or a screenshot harness; to debug "xcodebuild passed but nothing ran", a test that passes alone and fails in the suite, launch arguments that do not take effect, or a simulator/entitlement/App Group failure. Keywords: xcodebuild, xcrun simctl, XCUITest, XCUIApplication, iOS simulator, simulator screenshot, build-for-testing, test-without-building, SIMCTL_CHILD, TEST_RUNNER_, xcodegen, headless simulator.
author: loop (https://github.com/loop)
license: MIT
platforms: [macos]
---

# Testing an iOS app in a headless simulator

The goal: an agent with only a shell can build the app, exercise it in a simulator, and get back
evidence it can actually read. No Xcode window, no visible simulator, no foreground focus.

## Why this works at all — read this first

Most confusion here comes from thinking the simulator is a window you must be looking at.

- **The simulator is a daemon, not a window.** `xcrun simctl` talks to
  `com.apple.CoreSimulator.CoreSimulatorService`, a launchd XPC service. Booting a device starts
  `launchd_sim`, which spawns SpringBoard and your app as ordinary macOS processes against the runtime
  root. **`Simulator.app` is only a viewer** attached to a device the daemon already owns. Everything
  below works with it closed — check with `pgrep -lf Simulator.app` (nothing) while
  `pgrep -lf CoreSimulator` shows the service running.
- **"Foreground" means inside the simulated device.** `simctl launch` makes the app frontmost in the
  simulated SpringBoard. The Mac's window server, active Space, and lock state are irrelevant.
- **XCUITest drives the app from inside the device.** A UI-test target builds a second bundle,
  `<Target>UITests-Runner.app`. `xcodebuild test` installs both, and the runner reaches the app through
  the Accessibility tree via `testmanagerd`, synthesizing HID events into the device's own event
  stream. That path never crosses the Mac window server and needs no Screen Recording or Accessibility
  permission — which is why it runs headless, over SSH, and in CI.
  **Caveat:** XCUITest against a *macOS* app is the opposite — it needs real foreground focus and
  Accessibility permission. This skill is simulator-only.
- **Screenshots read the framebuffer, not the screen.** `xcrun simctl io <dev> screenshot out.png`
  asks CoreSimulator for the device's framebuffer. Works with no window and a locked Mac.

## Setup check

```sh
xcodebuild -version
xcrun simctl list devices available | grep -i iphone   # pick a name for SIM
xcrun simctl list devices booted                       # may be empty; scripts boot on demand
command -v xcbeautify xcodegen swiftlint                # optional, all improve the loop
```

Set one variable everywhere and default it: `SIM="${SIM:-iPhone 17}"`. Name-based destinations
(`platform=iOS Simulator,name=$SIM`) survive Xcode updates better than UDIDs.

## The four commands

Give the repo exactly four entry points and put them in `CLAUDE.md` as the definition of done. Copyable
implementations are in **[references/harness-scripts.md](references/harness-scripts.md)**.

| Script | What it proves | Simulator? |
|---|---|---|
| `./scripts/build.sh` | compiles, zero warnings, entitlements + resources present in the built product | no |
| `./scripts/test.sh` | domain logic, via `swift test` on the host | no |
| `./scripts/uitest.sh [Suite]` | a control is **reachable**, a sheet dismisses, a flow completes | yes |
| `./scripts/run.sh out/x.png` | what the user actually sees | yes |

Keep testable logic in a host-testable SPM package. UI-framework targets are device-only, so
`swift test` cannot compile them — anything data-shaped moved out of the UI target is coverage you get
for 0.02s instead of 50s.

## The rule that makes this agent-usable

**Raw `xcodebuild` output is not an observation surface.** Tens of thousands of lines, and its summary
line lies. Every simulator script must:

1. Tee the full run to a temp log; print only result lines and `error:` lines.
2. **Count the tests that started, and fail on zero.** `xcodebuild` prints `** TEST SUCCEEDED **` when
   it runs zero tests — a new test file the project generator has not picked up looks exactly like a
   pass.
3. **Report skips separately and loudly.** A test that always skips is indistinguishable from one that
   always passes, and worse, because someone wrote it believing it told them something.

```bash
RAN=$(grep -cE "Test Case .*started" "$LOG" || true)
[[ "$RAN" -eq 0 ]] && { echo "FAILED: no tests ran. xcodebuild calls that success; it is not."; exit 1; }
SKIPPED=$(grep -cE "Test Case .*skipped" "$LOG" || true)
if (( SKIPPED > 0 )); then echo "WARNING: $SKIPPED of $RAN skipped. A skip is not a pass."; fi
echo "$((RAN - SKIPPED)) UI tests ran, $SKIPPED skipped."
```

## Two independent channels — use both

They see different defects, and neither substitutes for the other.

**Accessibility tree (XCUITest)** — catches what a screenshot cannot: a chip covering the control
beneath it, four tab bars stacked in the tree, a row whose label exists while the row is dead.
- Use `isHittable`, not just `waitForExistence`. The latter answers "is it in the tree", which is true
  for elements underneath other elements.
- **Assert positively.** `XCTAssertFalse(app.staticTexts["148"].exists)` passes on a blank screen. Pair
  every absence check with something proving you are on the right screen.
- **Relaunch, never `activate()`.** `activate()` foregrounds an existing process, so launch arguments
  never apply and a sheet the previous test left open blocks yours. `app.terminate()` then
  `app.launch()`.
- Accessibility identifiers are API. A rename surfaces as a timeout, not a compile error — grep first.

**Pixels (`simctl io screenshot`)** — catches content that lies: hardcoded stats, bad pluralisation, a
spinner where a result should be.
- **Read the screenshot, do not just take it.** Open the PNG and look at it. This is the step that gets
  skipped and the one that finds fabricated numbers.
- Add a **screenshot harness**: one env var boots the app straight into one screen, so a capture is
  deterministic and diffable against a design.
  ```swift
  ProcessInfo.processInfo.environment["APP_SCREEN"]   // unset on every normal launch
  ```
- `simctl` will not forward a plain env var. Pass `SIMCTL_CHILD_APP_SCREEN=pantry`; the child sees it
  unprefixed. Under `xcodebuild test`, the prefix for the app under test is `TEST_RUNNER_`.
- Raise the delay before capture when async work is involved (`SHOT_DELAY=25`) or you screenshot the
  spinner.

## Controlling state — the trap that costs everyone an afternoon

**`-key value` launch arguments cannot be overridden.** They land in `NSArgumentDomain`, which wins on
every `UserDefaults` read for the life of the process. So `-app.hasOnboarded 0` *pins* the flag:
onboarding can never complete and the test fails against correct code.

Ship explicit **reset hooks** that *remove* keys instead of pinning them, read once at launch:

```swift
if UserDefaults.standard.bool(forKey: "AppResetOnboarding") {
    UserDefaults.standard.removeObject(forKey: "app.hasOnboarded")
}
```

```swift
app.launchArguments += ["-AppResetOnboarding", "1", "-AppResetLibrary", "1"]
```

Keep "reset to seeded" and "empty" as separate hooks — empty states are otherwise untestable. And a
"delete everything" must clear by writing an empty marked-seeded envelope, not by deleting files, or it
re-seeds and puts the data back.

## Signing, when extensions or entitlements are involved

Entitlements live **only in the code signature**. Under `CODE_SIGNING_ALLOWED=NO` the binaries are
linker-signed with no entitlements, so App Group containers resolve to `nil` and sharing silently does
nothing while every screen still looks right. No developer team is needed — ad-hoc (`-s -`) is enough,
since the simulator does not check who signed.

Consequences for the harness:

- **Split `build-for-testing` and `test-without-building`**, so there is a seam to sign at. A single
  `xcodebuild test` gives none, and the extension test can only skip itself.
- **Sign nested bundles first, then the app.** The app's seal covers `PlugIns`, so re-signing an
  extension afterwards invalidates it.
- **Assert the entitlement is in the built product**, since its absence is silent:
  ```sh
  codesign -d --entitlements - "$APP" 2>/dev/null | grep -q "group.com.example.App" || exit 1
  ```
- `xcrun simctl uninstall` before reinstalling when extension code changed — PluginKit serves a stale
  `.appex` across reinstalls of the same bundle id.

## Before believing a green run

Read **[references/traps.md](references/traps.md)** — every entry is a real way this tooling has
reported success while doing nothing.

The short version: **a green result is not evidence unless you know what red would have looked like.**
Break the feature on purpose, watch the test fail for the right reason, restore. Falsify with an
unconditional code change, not a flag — a flag that never reaches the app "proves" nothing.

## Adapting this

- **No XcodeGen** — drop `xcodegen generate` and the "zero tests" guard matters *more*: a file not added
  to the target is invisible.
- **Swift Testing instead of XCTest** — filters match the *function* name, and a filter matching nothing
  prints `Test run with 0 tests in 0 suites passed`. Count there too.
- **React Native / Flutter / Capacitor** — the simulator layer is identical (`simctl boot/install/launch/io`).
  Substitute the framework's own driver for XCUITest; keep the counting wrapper and the screenshot read.
- **CI** — everything here already runs unattended. Boot explicitly with
  `xcrun simctl bootstatus "$SIM" -b` and prefer `-resultBundlePath` for artifacts.
- **Model- or network-backed tests** — mark them, list them in one place, and let the fast path skip
  them. A non-deterministic assertion that fails one run in three randomly reddens the gate; sample
  best-of-three so a real regression (which misses every attempt) still fails.
