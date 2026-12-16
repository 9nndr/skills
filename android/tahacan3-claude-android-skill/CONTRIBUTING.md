# Contributing

Thanks for helping. This skill is most useful when its rules come from real problems, so the best contributions are
lessons you learned the hard way while building an Android app with an AI agent.

## What helps most

- **A rule that would have saved you time**, with the bug that taught it: what happened, how it showed up (a crash,
  a silent failure, a log line) and what fixed it.
- **Corrections**: outdated APIs, library versions, Play policies, or advice that is wrong on some Android versions.
- **Missing topics** that most apps need. Open an issue first for a new reference file so we can agree on its scope.
- **Script fixes**, especially on macOS and Linux, where the scripts are less tested.

## How the skill is organised

- `skills/android/SKILL.md` is loaded whenever the skill is used, so it stays short: hard rules, workflows and an index.
  Put details in a reference file, not here.
- `skills/android/references/*.md` hold one topic each and are read only when needed. Each must make sense on its own.
- `hooks/adb_guard.py` enforces the device safety rules. Any change to it needs a test in `tests/test_adb_guard.py`.

## Writing style

- English, plain and direct. Say what to do and why, in that order.
- Concrete numbers and commands over general advice ("a reminder 4 hours ahead fired about 1 hour late", not "may be
  delayed").
- No app names, package names, personal paths, emails or secrets. Examples use `com.example.app` and `emulator-5554`.
- Version numbers are examples with a date; tell the reader to check the current release.

## Before you open a pull request

```bash
python tests/check_repo.py                 # manifests, links, personal paths
python -m unittest discover -s tests       # hook tests
```

If you change behaviour users notice, add a line under `[Unreleased]` in `CHANGELOG.md`. When a version is released,
bump `version` in both `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` (CI checks they match).
Then rebuild the plugin directory edition, which leaves out the hook, scripts and agent:
`python tools/make_directory_branch.py` and `git push -f origin directory`.

## Safety

Never add advice that runs destructive commands (`adb uninstall`, `pm clear`, data deletion, settings changes) on a
user's real phone, and never weaken the hook to allow them. Test anything that touches a device on an emulator.
