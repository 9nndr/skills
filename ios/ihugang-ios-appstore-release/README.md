# ios-appstore-release

English | [简体中文](README.zh-CN.md)

One-command iOS App Store release pipeline, packaged as an [Agent Skill](https://agentskills.io) + drop-in scripts.

![One command. Bump to review.](image.png)

The whole release flow in a single command:

```
bump version → push tag to trigger GitHub Actions build & upload → wait for ASC processing
→ create version & copy metadata → update What's New → submit for review (Waiting for Review)
```

```bash
./scripts/release.sh 1.20            # fully unattended, ~20-40 minutes
./scripts/release.sh 1.20 --from ci  # if any stage fails, rerun the same command to resume
./scripts/release.sh --check         # first-time use: interactive setup for gh login / secret / asc auth
./scripts/release.sh --doctor-project  # read-only project config diagnostics (no modifications)
./scripts/release.sh --reconcile     # check interrupted submission status, confirm or retry
./scripts/release.sh --watch-submission <submissionId>   # poll review status, notify on the final state
```

## When to use

**Great fit:**

- **Routine iteration releases by indie devs / small teams** — every release follows the same fixed steps (bump version, build, upload to ASC, fill What's New, submit); pure repetitive work, the most worth automating
- **iOS projects hosted on GitHub and built with GitHub Actions** — the tag triggers a cloud build, so your local machine needs no Xcode signing setup; you can release from any Mac
- **Multiple apps sharing one pipeline** — the script has zero hardcoding; each project only needs its own `release.config.sh`, onboarding takes ~10 minutes
- **Working with an AI agent** — tell the AI "release 1.20" and it runs the whole flow, resumable anytime after an interruption

**Not a fit:**

- Non-GitHub CI (Xcode Cloud / Bitrise / Jenkins etc. require adapting the `push → ci` stages yourself)
- Releases needing per-version manual tuning of phased release, scheduled release, or other complex rollout strategies (though you can still configure those in ASC after submission)

**First release vs. upgrade** — both work, but they behave differently:

| | First release (nothing live on ASC yet) | Upgrade (a live version exists) |
|---|---|---|
| Metadata & screenshots | Fill them in manually on ASC first — the script does not create them | Copied from the previous version automatically |
| What's New | ASC rejects the field with a 409; the script skips the stage and keeps your text files for next time | Required for every locale in `LOCALES` |

## Features

- **Idempotent & re-entrant**: rerun the same command after a failure — completed stages are skipped based on real state (pbxproj / git tag / CI / ASC); never double-bumps the version or double-submits
- **Resume from any stage**: `--from bump|push|ci|build|stage|notes|submit`
- **Wrong-app guard**: the App ID in your config is verified against the bundle id in `project.pbxproj` (both locally and inside the workflow) — a mismatch aborts before anything is written, and `--check` offers to fix the config for you
- **Per-target version matrix**: after bumping, every build configuration's `MARKETING_VERSION` / `CURRENT_PROJECT_VERSION` is printed and compared; a lagging Widget or Extension target aborts the release instead of shipping half-bumped
- **Run-id binding**: the CI wait attaches to the run triggered by the current tag's commit, so a re-tagged release never waits on a stale run
- **Draft-aware staging**: an existing `PREPARE_FOR_SUBMISSION` draft with a different version number is renamed in place (keeping its metadata) instead of hitting a 409; version strings are compared normalized, so `1.00` and `1.0` match
- **Graded validation**: `asc validate` output is grouped by error / warning / info with remediation hints; blocking items stop the submission
- **Review watcher**: `--watch-submission` polls until the final state and fires a macOS notification plus an optional Slack/Feishu/DingTalk webhook
- **Fail-safe gates**: aborts if the target version is already in review / released; refuses to submit if What's New is missing or contains TODO; checks for existing submissions before re-running to prevent duplicates
- **Submission reconciliation**: `--reconcile` checks checkpoint state after an interrupted submit, queries ASC for the actual submission status, and advises whether to retry or wait
- **Project doctor**: `--doctor-project` runs read-only diagnostics on config, Git state, dependency locks, ASC/gh auth, and workflow file — no files are modified
- **Git LFS verification**: after checkout, the CI workflow explicitly detects LFS pointer files and pulls real content if needed, with a fail-closed check
- **Reproducible builds**: Podfile.lock and SPM Package.resolved are checked in CI; Gemfile.lock pins CocoaPods version via `bundle exec`
- **Project hooks**: optional `scripts/release-hooks/pre-archive.sh`, `post-archive.sh`, and `post-checkout.sh` hooks for custom build steps
- **Git workspace safety**: release commits use a temporary Git index (`GIT_INDEX_FILE`) to avoid including user-staged files; dirty pbxproj is detected before any phase
- **CI polling resilience**: quiet mode tracks consecutive query failures and aborts after 5 consecutive failures instead of polling indefinitely
- **Preflight checks**: verifies macOS, git/gh/asc/python3, gh & asc auth, the GitHub secret, and a distribution certificate before every release — including an asc capability probe that detects outdated versions missing required subcommands (suggests `brew upgrade asc`); anything missing prints a copy-pastable fix, and `--check` mode sets it up interactively (including auto base64-encoding the .p8 into a GitHub secret)
- **Zero hardcoding**: all project parameters live in `release.config.sh`; the script itself is project-agnostic and compatible with macOS's stock bash 3.2
- **Bilingual output**: all runtime messages follow your environment language (`$LC_ALL`/`$LANG` starting with `zh` → Chinese, otherwise English); override with `RELEASE_LANG=zh` or `RELEASE_LANG=en`
- **iOS & macOS apps**: Mac App Store releases work too — set `PLATFORM="MAC_OS"` in the config and the workflow's `DESTINATION` to `generic/platform=macOS`
- **ExportOptions generator**: `--gen-export-plist [app-store-connect|development|release-testing|enterprise]` instead of hand-editing XML

## Dependencies

macOS only (the release script runs locally; asc credentials live in the Keychain — builds happen on GitHub Actions macOS runners, so no local Xcode signing setup is needed).

[gh](https://cli.github.com), [asc](https://github.com/rudrankriyam/App-Store-Connect-CLI), python3, git

```bash
brew install gh asc
```

## Use as an Agent Skill

Install by cloning into your agent skills directory:

```bash
# Claude Code
git clone https://github.com/ihugang/ios-appstore-release.git ~/.claude/skills/ios-appstore-release

# Generic agents (Qoder, Codex, etc.)
git clone https://github.com/ihugang/ios-appstore-release.git ~/.agents/skills/ios-appstore-release
```

Then tell the AI "release 1.20". Instructions live in [SKILL.md](SKILL.md); battle-tested troubleshooting in [reference.md](reference.md).

## Manual setup (no AI required)

1. Copy `templates/release.sh` → `scripts/release.sh` in your project (`chmod +x`, no edits needed)
2. Copy `templates/release.config.sh` → `scripts/release.config.sh`, fill in the `<EDIT>` items per the comments
3. Copy `templates/ios-release.yml` → `.github/workflows/`, update the `# EDIT` markers (WORKSPACE **or** PROJECT, PBXPROJ, SCHEME, BUNDLE_ID, ASC_APP_ID, Team, ASC Key); for a macOS app also set `DESTINATION: generic/platform=macOS`
4. Add `ITSAppUsesNonExemptEncryption` = `NO` to Info.plist (if applicable), and run `./scripts/release.sh --gen-export-plist` if the project has no `ExportOptions.plist` yet
5. Once `./scripts/release.sh --check` is all green, you're ready to release

The workflow runs on `macos-26` (Xcode 26 + iOS 26 SDK) by default. Projects that don't need the iOS 26 SDK can switch to the
less-contended runner with `gh variable set RUNNER_LABEL --body macos-15` (plus `XCODE_VERSION` → `16.x`).

Security boundary: the `.p8` private key never enters the repo — it is piped directly into a GitHub secret; asc credentials are stored in the local Keychain.

## License

MIT
