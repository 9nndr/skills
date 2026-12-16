# mobile-release

[![Tests](https://github.com/fabiojonathanarifin/mobile-release/actions/workflows/test.yml/badge.svg)](https://github.com/fabiojonathanarifin/mobile-release/actions/workflows/test.yml)

Run this before your first App Store or Google Play submission.

`mobile-release` is a free agent skill for Expo apps. It catches a wrong bundle ID, preview build, or missing local variable before you start an EAS build. Then it walks you through the store steps that code alone can't check, from setting up the app record to giving a reviewer access.

## Try it without an account

Run this with Bash and a [supported Node.js LTS release](https://nodejs.org/en/about/previous-releases). The sample uses saved EAS config and runs offline. It intentionally points at a preview bundle ID.

```bash
git clone https://github.com/fabiojonathanarifin/mobile-release.git
cd mobile-release
EXPO_PUBLIC_API_URL=https://api.example.com bash scripts/check_env.sh ios production \
  examples/mobile-release.json --stdin < examples/eas-config.ios-preview.json
```

```text
FAIL ios.bundleIdentifier differs from the expected identifier.
```

Try the matching config to see the same check pass.

```bash
EXPO_PUBLIC_API_URL=https://api.example.com bash scripts/check_env.sh ios production \
  examples/mobile-release.json --stdin < examples/eas-config.ios.json
```

## Install the skill

Choose your agent and clone the skill into its user skills directory.

```bash
# Codex
git clone https://github.com/fabiojonathanarifin/mobile-release.git ~/.agents/skills/mobile-release

# Claude Code
git clone https://github.com/fabiojonathanarifin/mobile-release.git ~/.claude/skills/mobile-release
```

> Run mobile-release for my first Google Play submission. Tell me what's verified and what still needs the Play Console.

To share the skill with a team through an app repo, copy the skill folder into that repo's `.agents/skills/` or `.claude/skills/` without the cloned `.git` directory.

You can run the shell check on its own. Copy [the example config](examples/mobile-release.json) into the Expo app directory as `mobile-release.json`, fill in the expected values, and run this from that directory with your project's authenticated EAS CLI on PATH.

```bash
bash /path/to/mobile-release/scripts/check_env.sh ios production mobile-release.json
```

Use `android` for Google Play and replace `production` with your build profile. For a monorepo, run from the Expo app directory rather than the repository root.

## What it checks

| Stage | What you verify |
| --- | --- |
| Before an EAS build | Bundle ID or Android package, store distribution, and optional version, project ID, environment, channel, and local variables |
| Before uploading | Signed artifact, build number, store account, app record, and testing destination |
| Before review | Installed build, listing assets, live support and legal links, privacy disclosures, reviewer access, paywalls, rating prompt timing, and account flows |
| Before going live | App-specific declarations, country availability, release timing, and a plan to check the public build |

Read [the first-release checklist](references/first-release.md), [the review readiness checklist](references/review-readiness.md), [platform gates](references/platform-gates.md), [the EAS runbook](references/expo-release.md), or [the store evidence guide](references/store-evidence.md). The checklist helps you verify readiness for review. The store makes the approval decision.

## Configure the preflight

The only required target field in `mobile-release.json` is `identifier`. Set `buildVersion` to compare the local Expo value, using a string for iOS or a positive integer for Android. EAS remote versioning and native settings can change what ships. List variable names in `requiredLocalEnv` to check the shell environment. Keep their values outside the file.

A failed check exits `1`. Invalid input or an unavailable EAS config exits `2`. The check prints field names and results, then leaves build and upload as separate steps.

## Fork it

Use your own profile names and add app-specific device checks. Run `node --test scripts/check-env.test.mjs` before opening a pull request. For a bug report, include the platform, EAS CLI version, command, and redacted output. Use synthetic values for any example config. The skill is also bundled with [fstack](https://github.com/fabiojonathanarifin/fstack).

[MIT license](LICENSE)
