# Traps

Ways this tooling reports success while doing nothing, and ways a plausible change breaks something
invisible. Every entry has actually happened on a real project.

The thread running through all of them: **a green result is not evidence unless you know what a red one
would have looked like.** If you cannot make a check fail on purpose, you have not verified anything.

---

## Tests that pass without testing

### `xcodebuild` prints `** TEST SUCCEEDED **` when it runs zero tests

A new test file the project generator has not picked up looks exactly like a pass. Count started tests
and fail on zero.

**Same for Swift Testing / `swift test --filter`.** A filter matching nothing prints
`Test run with 0 tests in 0 suites passed`. A falsification run once "succeeded" this way because the
filter pattern was wrong. Swift Testing filters match the **function** name, not the display name in
quotes.

### A test that always skips is indistinguishable from one that always passes

A share-extension test gated itself on an environment variable it never received, while the wrapper
grepped only for `passed|failed` and counted *started* tests. The suite reported "30 UI tests ran" with
one of them doing nothing at all. It was caught only by noticing a suite name missing from a list nobody
had asked for.

Report skips separately. If you add a self-skipping test, make sure the runner can actually satisfy the
condition.

### A test can pass alone and fail in the suite

Both from leftover state, in one afternoon:

- `app.activate()` foregrounds an **existing** process. In a full run the previous test had left the app
  running with an editor sheet on screen, so the launch arguments never applied and SwiftUI would not
  present a second sheet over the first. Fix: `terminate()` then `launch()`.
- A test waited on a share sheet's `Copy` button, which system services populate asynchronously. It
  appeared within 15s alone and not on a busier simulator. Fix: assert on the **filename** in the sheet
  header, rendered straight from the item — faster *and* stronger, since the filename proves a real
  document reached the sheet.

**Never assume a UI test starts from a known state. Relaunch, don't activate.**

### Asserting absence passes when the screen fails to render

`XCTAssertFalse(app.staticTexts["148"].exists)` passes just as happily on a blank screen. Pair every
absence assertion with a positive one proving you are looking at the right screen.

Related: a row's **label** can exist while the row is dead. A disabled variant carries the same label and
is equally hittable — so assert the label is hittable *and* that the disabled-state subtitle is absent.
Without that, an empty data set and a broken exporter looked identical, and the real failure surfaced two
assertions later as something unrelated.

### `waitForExistence` is true for off-screen elements

It answers "is this in the accessibility tree", not "can the user touch it". Use `isHittable` when
reachability is the question — it is what caught navigation chips covering the controls beneath them,
which no screenshot showed.

### A screenshot harness can ignore its own environment variable

Nine identical images were produced by a harness silently dropping `SIMCTL_CHILD_…`. `simctl` forwards
**only** `SIMCTL_CHILD_`-prefixed variables; `xcodebuild test` forwards `TEST_RUNNER_`-prefixed ones to
the app under test. If every capture looks the same, suspect the plumbing before the app, and make an
unknown screen name render a **visible** error rather than the real app.

---

## Launch arguments and state

### `NSArgumentDomain` cannot be written over

`-key value` on the command line lands in `NSArgumentDomain`, which **wins on every read for the life of
the process**. `-app.hasOnboarded 0` pins the flag: onboarding can never complete, and the test fails
against perfectly correct code. Hit twice on one project.

Use reset hooks that **remove** the key instead of pinning it.

### Reset hooks are per-store and easy to half-apply

"Reset to seeded" and "empty" are different hooks, and both are needed — empty states are otherwise
undrivable. And a "delete everything" must clear by **writing an empty envelope marked as seeded**, not
by deleting files: deleting re-seeds, and a delete that puts the data back is worse than one that fails.

---

## Simulator and extensions

### PluginKit serves a stale `.appex` across reinstalls of the same bundle id

Two debugging runs failed against an extension binary containing text that had already been deleted. Run
`xcrun simctl uninstall <dev> <bundle-id>` first when testing extension changes.

### A stray SpringBoard alert will break an unrelated test

An account-verification alert was on screen *before* one test launched anything, left by an earlier test,
and the share sheet had nowhere to appear. Not reliably reproducible. Install an interruption monitor and
dismiss SpringBoard alerts **by button label**, not by alert title — naming the title leaves the next
unrelated alert to break the run identically.

### Unsigned builds silently have no entitlements

Under `CODE_SIGNING_ALLOWED=NO` the binaries are linker-signed with no entitlements at all, so
`containerURL(forSecurityApplicationGroupIdentifier:)` returns `nil` and every share fails while every
screen still looks right. Measured both directions: unsigned → nil container; ad-hoc signed with the
entitlements file → resolves.

Passing entitlements any other way does not work — `-sectcreate __TEXT __entitlements` included. **The
signature is the mechanism.** No team is needed; the simulator does not check who signed. A device build
and TestFlight are a different matter.

### Sign nested bundles before the outer app

The app's seal covers what is inside `PlugIns`, so signing the app first and the extension second
invalidates it.

### `simctl boot` on an already-booted device is an error

`|| true` it, and follow with `xcrun simctl bootstatus "$SIM" -b` to wait for a usable device rather
than racing the install.

---

## Timing

### Don't chase timing with longer sleeps

Find something deterministic to wait for. A `sleep` around system chrome (Safari's toolbar, a share
sheet) is a last resort and should be commented as one.

The exception is the screenshot delay: a capture 2s after launch photographs the spinner when the work
behind the screen takes 5–25s. Raise `SHOT_DELAY` for those, and prefer waiting on a rendered value in a
UI test where you can.

---

## Reviewing your own claims

### Anchor your greps

A poll script matched `*AVAILABLE*` and therefore matched `UNAVAILABLE`, reporting success on failure.
Anchor the pattern, and prove it both ways — confirm it matches what should match **and** rejects what
should not.

### Falsify before claiming a test is meaningful

A sabotage run once "proved" a test could fail when the sabotage never reached the app (a
`TEST_RUNNER_`-prefixed variable did not propagate as expected) and the failure was an unrelated timing
flake. The correct falsification is an **unconditional code change**, rebuilt, run, and reverted.

If you claim a test would have caught a bug, make it fail on purpose first.

### Model-backed and network tests are not deterministic — sample, don't assume

One test took a single sample from an on-device model and asserted on it. Measured: it failed about **one
run in three** on correct code, randomly reddening the gate. Best-of-three still fails outright if the
capability regresses — a broken model misses every attempt, not two in three.

Tests that use the network do so on purpose in some suites (pasting a real URL, driving Safari). A red run
there can mean "no network", "that site changed its markup", or "Safari moved a button" rather than "the
build is broken". **Read the failure before believing it** — and never "fix" a site change by weakening an
assertion.

### `curl` is not the app

A site returning 403 to `curl` returns 200 to `URLSession`. Do not diagnose network behaviour with a
different client stack than the one that ships.
