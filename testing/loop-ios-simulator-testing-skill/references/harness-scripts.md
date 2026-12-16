# Harness scripts

Copyable implementations. Substitute `App`/`MyApp`/`com.example.App` and the target names. Each is
`set -euo pipefail` and `cd "$(dirname "$0")/.."` so it can be run from anywhere.

Shared conventions:

- `SIM="${SIM:-iPhone 17}"` — one override for every script.
- Destinations by **name**, not UDID: `-destination "platform=iOS Simulator,name=${SIM}"`.
- Resolve the built app path from build settings rather than guessing a path:
  ```sh
  APP=$(xcodebuild -project App.xcodeproj -scheme App \
    -destination "platform=iOS Simulator,name=${SIM}" -configuration Debug -showBuildSettings 2>/dev/null \
    | awk '/ BUILT_PRODUCTS_DIR =/{d=$3} / FULL_PRODUCT_NAME =/{n=$3} END{print d"/"n}')
  ```

---

## scripts/build.sh — compile, sign, assert

```bash
#!/usr/bin/env bash
# Build for the simulator. Unsigned by xcodebuild, then ad-hoc signed so entitlements exist.
set -euo pipefail
cd "$(dirname "$0")/.."

# Lint first so a bug-class violation stops the build rather than being noticed later.
if command -v swiftlint >/dev/null; then
  swiftlint lint --quiet 2>/dev/null || { echo "Lint error. Run ./scripts/lint.sh."; exit 1; }
fi

SIM="${SIM:-iPhone 17}"
if command -v xcodegen >/dev/null; then xcodegen generate --quiet; fi

set -o pipefail
xcodebuild -project App.xcodeproj -scheme App \
  -destination "platform=iOS Simulator,name=${SIM}" -configuration Debug \
  CODE_SIGNING_ALLOWED=NO CODE_SIGNING_REQUIRED=NO CODE_SIGN_IDENTITY="" \
  build | { command -v xcbeautify >/dev/null && xcbeautify || cat; }

APP=$(xcodebuild -project App.xcodeproj -scheme App \
  -destination "platform=iOS Simulator,name=${SIM}" -configuration Debug -showBuildSettings 2>/dev/null \
  | awk '/ BUILT_PRODUCTS_DIR =/{d=$3} / FULL_PRODUCT_NAME =/{n=$3} END{print d"/"n}')

# Ad-hoc sign. Entitlements live ONLY in the code signature: unsigned means App Group containers
# resolve to nil and sharing silently does nothing. Nested bundles first — the app's seal covers PlugIns.
if [[ -d "${APP}" ]]; then
  for ext in "${APP}"/PlugIns/*.appex; do
    [[ -d "${ext}" ]] || continue
    ENT="ShareExtension/AppShareExtension.entitlements"
    if [[ "${ext}" == *AppShareExtension.appex && -f "${ENT}" ]]; then
      codesign -f -s - --entitlements "${ENT}" "${ext}" >/dev/null 2>&1
    else
      codesign -f -s - "${ext}" >/dev/null 2>&1
    fi
  done
  codesign -f -s - --entitlements App.entitlements "${APP}" >/dev/null 2>&1

  # Asserted, not assumed: a missing App Group crashes nothing and breaks everything.
  for bundle in "${APP}" "${APP}/PlugIns/AppShareExtension.appex"; do
    [[ -d "${bundle}" ]] || continue
    codesign -d --entitlements - "${bundle}" 2>/dev/null | grep -q "group.com.example.App" || {
      echo "FAILED: no App Group entitlement in $(basename "${bundle}")."; exit 1; }
  done
  echo "Signing: App Group present."
fi

# Assert bundled resources whose absence is silent — e.g. custom fonts falling back to the system face,
# which looks almost right and stops honouring Dynamic Type.
if [[ -d "${APP}" ]]; then
  MISSING=()
  for face in Inter-Regular Inter-Bold; do [[ -f "${APP}/${face}.ttf" ]] || MISSING+=("${face}.ttf"); done
  if (( ${#MISSING[@]} )); then echo "FAILED: missing faces: ${MISSING[*]}"; exit 1; fi
  plutil -extract UIAppFonts raw "${APP}/Info.plist" >/dev/null 2>&1 || {
    echo "FAILED: UIAppFonts missing from Info.plist."; exit 1; }
  echo "Fonts: present and registered."
fi
```

---

## scripts/run.sh — boot, install, launch, screenshot

```bash
#!/usr/bin/env bash
# Build, boot the simulator, install, launch, screenshot. No Simulator.app involved.
set -euo pipefail
cd "$(dirname "$0")/.."

SIM="${SIM:-iPhone 17}"
BUNDLE_ID="com.example.App"
OUT="${1:-out/app.png}"

./scripts/build.sh

APP_PATH=$(xcodebuild -project App.xcodeproj -scheme App \
  -destination "platform=iOS Simulator,name=${SIM}" -configuration Debug -showBuildSettings 2>/dev/null \
  | awk '/ BUILT_PRODUCTS_DIR =/{d=$3} / FULL_PRODUCT_NAME =/{n=$3} END{print d"/"n}')

xcrun simctl boot "${SIM}" 2>/dev/null || true          # already-booted is not an error
xcrun simctl bootstatus "${SIM}" -b >/dev/null 2>&1 || true
xcrun simctl install "${SIM}" "${APP_PATH}"
xcrun simctl launch "${SIM}" "${BUNDLE_ID}" >/dev/null

mkdir -p "$(dirname "${OUT}")"
sleep "${SHOT_DELAY:-2}"                                 # raise to 25 when async work is involved
xcrun simctl io "${SIM}" screenshot "${OUT}"
echo "screenshot → ${OUT}"
```

Usage — the env var reaches the app **only** with the `SIMCTL_CHILD_` prefix; the child sees it
unprefixed:

```sh
./scripts/run.sh out/home.png
SIMCTL_CHILD_APP_SCREEN=pantry ./scripts/run.sh out/pantry.png
SIMCTL_CHILD_APP_SCREEN=create SHOT_DELAY=25 ./scripts/run.sh out/create.png
```

Then **open the PNG and look at it.**

---

## scripts/uitest.sh — build, sign, run, count

The core script. Two `xcodebuild` invocations so there is a point at which to sign, and a count at the
end because the summary line lies.

```bash
#!/usr/bin/env bash
# Drive the app in the simulator.
#
#   ./scripts/uitest.sh              everything
#   ./scripts/uitest.sh RecipeFlow   one suite
#
# xcodebuild reports ** TEST SUCCEEDED ** when it runs *zero* tests, which is how a newly added file
# the generator has not picked up looks like a pass. Hence the count at the end.
set -euo pipefail
cd "$(dirname "$0")/.."

SIM="${SIM:-iPhone 17}"
SUITE="${1:-}"
ONLY="AppUITests"
[[ -n "${SUITE}" ]] && ONLY="AppUITests/${SUITE}Tests"

if command -v xcodegen >/dev/null; then xcodegen generate >/dev/null; fi
LOG=$(mktemp)

# Build and run as two steps so the app can be signed in between. A single `xcodebuild test` gives no
# seam to sign at, so an extension test can only skip itself — and a test that always skips is
# indistinguishable from one that always passes.
set +e
xcodebuild build-for-testing -project App.xcodeproj -scheme App \
  -destination "platform=iOS Simulator,name=${SIM}" \
  CODE_SIGNING_ALLOWED=NO > "${LOG}" 2>&1
STATUS=$?
set -e
if [[ "${STATUS}" -ne 0 ]]; then
  grep -E "^.*error:" "${LOG}" | head -20 || true
  echo "FAILED: build-for-testing failed."; exit "${STATUS}"
fi

APP=$(xcodebuild -project App.xcodeproj -scheme App \
  -destination "platform=iOS Simulator,name=${SIM}" -showBuildSettings 2>/dev/null \
  | awk '/ BUILT_PRODUCTS_DIR =/{d=$3} / FULL_PRODUCT_NAME =/{n=$3} END{print d"/"n}')

if [[ -d "${APP}" ]]; then
  for ext in "${APP}"/PlugIns/*.appex; do
    [[ -d "${ext}" ]] || continue
    codesign -f -s - "${ext}" >/dev/null 2>&1
  done
  codesign -f -s - --entitlements App.entitlements "${APP}" >/dev/null 2>&1
fi

set +e
# TEST_RUNNER_-prefixed variables are passed into the app under test.
TEST_RUNNER_APP_SHARE_E2E=1 \
xcodebuild test-without-building -project App.xcodeproj -scheme App \
  -destination "platform=iOS Simulator,name=${SIM}" \
  -only-testing:"${ONLY}" >> "${LOG}" 2>&1
STATUS=$?
set -e

grep -E "Test Case .*(passed|failed|skipped)" "${LOG}" || true
grep -E "^.*error:" "${LOG}" | head -20 || true

RAN=$(grep -cE "Test Case .*started" "${LOG}" || true)
if [[ "${RAN}" -eq 0 ]]; then
  echo "FAILED: no tests ran. xcodebuild calls that a success; it is not."
  exit 1
fi

# Skips reported separately and loudly, because they were being counted as tests that ran.
SKIPPED=$(grep -cE "Test Case .*skipped" "${LOG}" || true)
if [[ "${SKIPPED}" -gt 0 ]]; then
  echo ""
  echo "WARNING: ${SKIPPED} of ${RAN} tests skipped. A skip is not a pass — the reason is above."
fi

echo "$((RAN - SKIPPED)) UI tests ran, ${SKIPPED} skipped."
exit "${STATUS}"
```

---

## scripts/test.sh — host-side domain tests

No simulator. Pure-Swift packages test in ~0.02s, so this is the tight loop; keep anything
data-shaped here rather than in the UI target.

```bash
#!/usr/bin/env bash
# Domain suite. Pure Swift, no UI dependency, so it tests on the host.
#   ./scripts/test.sh          everything
#   ./scripts/test.sh --fast   skip the slow/non-deterministic suites
set -euo pipefail
cd "$(dirname "$0")/../Packages/AppCore"

SLOW_SUITES=(OnDeviceMatrixTests TextExtractionTests)

if [[ "${1:-}" == "--fast" ]]; then
  ARGS=(); for s in "${SLOW_SUITES[@]}"; do ARGS+=(--skip "${s}"); done
  # Checked on reported *test* duration, not wall-clock: wall-clock includes compilation, so a clean
  # build made this warn on a perfectly good run.
  OUT=$(swift test "${ARGS[@]}" 2>&1); echo "${OUT}"
  D=$(echo "${OUT}" | sed -n 's/.*passed after \([0-9.]*\) seconds.*/\1/p' | tail -1)
  if [[ -n "${D}" ]] && awk "BEGIN{exit !(${D} > 2)}"; then
    echo "WARNING: --fast ran ${D}s of test time. A slow suite is probably not being skipped."
  fi
else
  swift test
fi
```

---

## The UI test target

XcodeGen (`project.yml`). The two lines that matter are `type` and `TEST_TARGET_NAME` — they are what
produce the in-simulator `-Runner.app` that drives the app.

```yaml
  AppUITests:
    type: bundle.ui-testing
    platform: iOS
    sources:
      - path: UITests
    dependencies:
      - target: App
    settings:
      base:
        TEST_TARGET_NAME: App
```

## Screenshot harness in the app

One env var, read once, unset on every normal launch. Show a visible error for an unknown name — a
mistyped screen should not silently look like the real app.

```swift
@MainActor
enum ScreenHarness {
    static var requested: String? {
        guard let raw = ProcessInfo.processInfo.environment["APP_SCREEN"] else { return nil }
        let name = raw.trimmingCharacters(in: .whitespacesAndNewlines).lowercased()
        return name.isEmpty ? nil : name
    }

    @ViewBuilder static func view(for name: String) -> some View {
        switch name {
        case "home":   HomeScreen()
        case "pantry": PantryScreen()
        default:       UnknownScreen(name: name)   // visible, not silent
        }
    }
}
```

## A UI test worth trusting

```swift
final class NutritionFlowTests: XCTestCase {
    override func setUp() { continueAfterFailure = false }

    private func launch() -> XCUIApplication {
        let app = XCUIApplication()
        // Reset hooks REMOVE keys. `-app.hasOnboarded 0` would pin the flag in NSArgumentDomain.
        app.launchArguments += ["-app.hasOnboarded", "1", "-AppResetLibrary", "1"]
        app.launch()          // launch, never activate()
        return app
    }

    /// A stray SpringBoard alert left by an earlier test has broken an unrelated one. Dismiss by
    /// button label, not alert title, so the next unrelated alert does not break the run identically.
    private func dismissSystemAlerts() {
        let springboard = XCUIApplication(bundleIdentifier: "com.apple.springboard")
        for label in ["Not Now", "Cancel", "Dismiss", "OK", "Close"] {
            let button = springboard.buttons[label]
            if button.exists, button.isHittable { button.tap() }
        }
    }

    func testMacrosAreReachableAndQualified() {
        dismissSystemAlerts()
        let app = launch()

        let row = app.buttons["recipe-row-brownies"]
        XCTAssertTrue(row.waitForExistence(timeout: 10), "the seeded recipe was not in the library")
        XCTAssertTrue(row.isHittable, "the row is in the tree but covered")   // not just existence
        row.tap()

        // Positive assertion proving we are on the right screen, before any absence check.
        XCTAssertTrue(app.staticTexts["PER SERVING"].waitForExistence(timeout: 10))

        let coverage = app.staticTexts.containing(
            NSPredicate(format: "label CONTAINS 'ingredients'")).firstMatch
        XCTAssertTrue(coverage.waitForExistence(timeout: 5),
                      "no coverage line — the number is presented with nothing to qualify it")
    }
}
```
