# Maestro — driving the app to the screen you want to capture

Maestro runs the same YAML flow on iOS and Android, which makes it the right tool for "navigate to
screen X, then capture". Confidence marks as defined in SKILL.md.

---

## Install and run

```bash
curl -fsSL "https://get.maestro.mobile.dev" | bash    # requires Java 17+
maestro test flow.yaml
maestro test flows/ --format junit --output report.xml
maestro test flow.yaml --device <udid> -p ios
maestro studio
```

`[verified: mobile-dev-inc/maestro README]` for the install command, the Java 17+ requirement, and
Android/iOS/web support.

`maestro test` options `[verified: maestro-cli TestCommand.kt]`: `--config`, `--shard-split`,
`--shard-all`, `-c/--continuous`, `-e/--env`, `--format`, `--test-suite-name`, `--output`,
`--debug-output`, `--test-output-dir`, `--flatten-debug-output`, `--include-tags`, `--exclude-tags`,
`--headless` (web only), `--screen-size` (web only), `--analyze`, `--reinstall-driver`,
`--apple-team-id`, `-p/--platform`, `--device`/`--udid`. `-s/--shards` is deprecated in favour of
`--shard-split`/`--shard-all`.

`--test-output-dir` is described as *"Directory for this run's artifacts — manifest.json,
commands.json, logs/, takeScreenshot/, and startRecording/"* `[verified: TestCommand.kt]` — that is
where in-flow captures land.

---

## The pattern to use

**Use Maestro to drive the app into a state; take the actual store-grade capture with the native
tool** (`xcrun simctl io booted screenshot` / `adb exec-out screencap -p`). Maestro's own
`takeScreenshot` is convenient but gives you no control over `--mask` or `--type`, which is exactly
what determines whether the PNG carries an alpha channel. `takeScreenshot`'s documented field list
(`path`, `label`, `optional`, `cropOn`) has no mask or format option `[verified: YamlFluentCommand.kt]`.

Two workable shapes:

**A. Flow pauses, host captures.** Split the flow into per-screen files and capture between runs:

```bash
maestro test flows/01_home.yaml   -p ios --device "$UDID"
xcrun simctl io booted screenshot --type png --mask ignored shots/01_home.png

maestro test flows/02_search.yaml -p ios --device "$UDID"
xcrun simctl io booted screenshot --type png --mask ignored shots/02_search.png
```

**B. Flow captures, you re-encode.** Use `takeScreenshot` for speed during iteration, then run every
image through the alpha-stripping ffmpeg pass in `ffmpeg-images.md` before upload.

---

## Flow YAML

```yaml
# flows/01_home.yaml
appId: com.example.myapp
---
- launchApp:
    clearState: true
    permissions:
      all: allow
    arguments:
      seedDemoData: true
- setDarkMode: false
- waitForAnimationToEnd
- takeScreenshot: 01_home

- tapOn: "Sign In"
- extendedWaitUntil:
    visible: "Dashboard"
    timeout: 10000
- waitForAnimationToEnd
- takeScreenshot: 02_dashboard
```

Command fields `[verified: maestro-orchestra YamlFluentCommand.kt]`:

| Command | Fields |
| :--- | :--- |
| `takeScreenshot` | `path`, `label`, `optional`, `cropOn` |
| `startRecording` | `path`, `label`, `optional` |
| `stopRecording` | `label`, `optional` |
| `launchApp` | `appId`, `clearState`, `clearKeychain`, `stopApp`, `permissions`, `arguments`, `label`, `optional` |
| `setLocation` | `latitude`, `longitude`, `label`, `optional` |

Also present in the supported-key list and useful for deterministic capture
`[verified: same file]`: `setPermissions`, `clearState`, `clearKeychain`, `setDarkMode`,
`toggleDarkMode`, `assertDarkMode`, `assertLightMode`, `setAirplaneMode`, `setOrientation`,
`waitForAnimationToEnd`, `addMedia`, `runScript`, `evalScript`, `scrollUntilVisible`,
`extendedWaitUntil`, `repeat`, `runFlow`, `retry`.

`takeScreenshot: <path>` takes a filename **without extension** and writes a `.png` relative to the
**Maestro workspace directory**, not the flow file's directory `[snippet]` — `docs.maestro.dev` was
blocked during recon. Confirm on the first run by looking for the file.

---

## Cross-platform targeting

The same flow file runs on both platforms — that is the point. Select the target with
`-p android` / `-p ios`, or pin a specific device with `--device <udid>`
`[verified: TestCommand.kt]`.

Keep platform differences out of the flow where possible. Where they are unavoidable, use separate
flow files per platform rather than conditionals, so a screenshot set is always traceable to one
file.

---

## What `maestro record` is not

```bash
maestro record flow.yaml --local out.mp4
```

`maestro record` is described in its own source as *"Render a beautiful video of your Flow - Great
for demos and bug reports"*, and the local renderer produces **25 fps at 1920 × 1080**
`[verified: maestro-cli RecordCommand.kt]`.

That is a **stylised demo video, not a raw device capture**, and it is the wrong shape for an App
Store app preview (which wants portrait device footage at Apple's preview resolutions). Use
`maestro record` for internal demos and bug reports only. For store video assets use
`simctl io recordVideo` / `adb shell screenrecord` — see the `store-preview-videos` skill.
