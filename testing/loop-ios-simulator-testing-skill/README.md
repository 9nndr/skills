# iOS Simulator Testing — Agent Skill

A skill for driving an iOS/iPadOS app in a **headless** simulator from the command
line, so an agent with only a shell can build it, exercise it, run XCUITests,
screenshot screens, and read the results. No Xcode window, no visible simulator,
no foreground focus.

Built for Claude Code / coding-agent skill directories,
but written tool-agnostically — the techniques apply to any agent that can run
shell commands on macOS with Xcode installed.

## Why the simulator is a daemon, not a window

`xcrun simctl` talks to `com.apple.CoreSimulator.CoreSimulatorService` (a launchd
XPC service). Booting a device spawns `launchd_sim`, which runs SpringBoard and
your app as ordinary macOS processes. **`Simulator.app` is only a viewer.**
Everything in this skill works with it closed, over SSH, and in CI.

## Contents

| File | What it covers |
|------|----------------|
| `SKILL.md` | The full playbook: setup, the four entry-point scripts, the "count tests, don't trust the summary line" rule, accessibility-vs-pixels channels, reset-hook state control, signing with entitlements |
| `references/harness-scripts.md` | Copyable `build.sh` / `run.sh` / `uitest.sh` / `test.sh`, the XCUITest target, the app-side screenshot harness, and a UI test worth trusting |
| `references/traps.md` | Every real way this tooling reports success while doing nothing — and how a plausible change breaks something invisible |

## Quick install

Clone (or copy) this directory and point your agent's skill directory at it:

```sh
git clone https://github.com/loop/ios-simulator-testing-skill
# Claude Code:
ln -s "$PWD/ios-simulator-testing-skill" ~/.claude/skills/ios-simulator-testing
```

The three entry-point scripts in `references/harness-scripts.md` give your repo
a definition of done:

- `./scripts/build.sh` — compiles, zero warnings, asserts entitlements + resources present
- `./scripts/test.sh` — host-side domain tests via `swift test` (fast loop)
- `./scripts/uitest.sh [Suite]` — XCUITest smoke suite with a fail-on-zero-tests guard
- `./scripts/run.sh out/x.png` — headless screenshot of what the user actually sees

## The core rule

**Raw `xcodebuild` output is not an observation surface.** Its summary line lies:
`** TEST SUCCEEDED **` prints even when zero tests ran. Every simulator script
counts the tests that actually started and fails on zero, and reports skips
separately — because a test that always skips is indistinguishable from one that
always passes.

## License

[MIT](LICENSE). Copyright (c) 2026 [@loop](https://github.com/loop).