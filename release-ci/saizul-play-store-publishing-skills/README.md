# play-store-publishing-skills

[![CI](https://github.com/saizul/play-store-publishing-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/saizul/play-store-publishing-skills/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/saizul/play-store-publishing-skills?sort=semver)](https://github.com/saizul/play-store-publishing-skills/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/saizul/play-store-publishing-skills?style=social)](https://github.com/saizul/play-store-publishing-skills/stargazers)

**Agent Skills that help Claude Code and Codex get Android apps through Google Play: pick the right Play Console account, pass the 12-tester closed test, write a listing that ranks and passes review, answer Data safety correctly, declare sensitive permissions, and recover from rejections.**

Publishing on Google Play is no longer "upload an APK". New personal accounts must run a closed
test before production, Data safety answers are compared with what your SDKs really do, a single
permission added by a library can block an update, and listing text is checked against the
metadata policy. These six skills turn that into repeatable checklists, with small offline scripts
for the parts that can be checked mechanically.

- **Deterministic checks.** Four standard-library-only Python scripts: a closed-test tracker, a
  store listing linter, a Data safety mapper for Android and Flutter projects, and an
  AndroidManifest.xml permission audit. Text or JSON output and CI-friendly exit codes.
- **Private by default.** Scripts are offline and read-only. Your code and tester list stay on
  your machine.
- **Built for Bangladesh and beyond.** Bangla listing copy and promotional-word checks (সেরা,
  ফ্রি), Bangla digits in dates, D-U-N-S notes for Bangladesh companies, client-agency workflows.
- **Tested.** 60+ unit tests on Python 3.10-3.13 in CI, plus a validator for the skill format and
  the plugin manifests.

> **Not affiliated with Google.** Google Play policies change often. The skills say so and point
> to the Play Console Help Center; check current rules before you pay, submit or appeal.

## Skills

| Skill | What it does | Try asking |
| --- | --- | --- |
| [play-console-account](skills/play-console-account/SKILL.md) | Personal vs organization account, D-U-N-S, verification, the closed-test gate, publishing a client's app with Users and permissions, and transferring an app between accounts | "I'm building an app for a client, whose Play Console account should publish it?" |
| [play-closed-testing](skills/play-closed-testing/SKILL.md) | Plans the closed test, tracks each tester's 14 continuous days from a CSV, finds the earliest apply date, and drafts honest production access answers | "When can I apply for production? Here is my tester sheet" |
| [play-store-listing-aso](skills/play-store-listing-aso/SKILL.md) | Title, short and full description and screenshot captions in English and Bangla; lints limits, promotional words, emoji, testimonials, keyword stuffing and keyword coverage | "Write my Play Store listing and check it against policy" |
| [play-data-safety](skills/play-data-safety/SKILL.md) | Maps SDKs and permissions in an Android or Flutter project to Data safety types and purposes, checks the privacy policy and the account deletion requirement | "Fill the Data safety form for this Flutter app" |
| [play-permission-declarations](skills/play-permission-declarations/SKILL.md) | Audits the merged manifest for SMS, background location, all files access, photo/video, exact alarm, foreground service and other restricted permissions; alternatives, declaration text, prominent disclosure, video plan | "Will any permission in my manifest get my update rejected?" |
| [play-policy-appeal](skills/play-policy-appeal/SKILL.md) | Reads the rejection, maps it to the policy and the place to fix, decides fix or appeal, and drafts a short reviewer note or appeal | "My update was rejected for Data safety, what do I do?" |

## Examples

```bash
# Closed test: who has 14 continuous days, and when can I apply?
python3 skills/play-closed-testing/scripts/closed_test_tracker.py testers.csv --today 2026-12-20

# Store listing lint with keyword coverage (Markdown or JSON input)
python3 skills/play-store-listing-aso/scripts/listing_lint.py listing.md --keywords "expense tracker,budget" --brand MyTaka

# Draft Data safety answers from a project folder
python3 skills/play-data-safety/scripts/data_safety_map.py ~/code/my_flutter_app

# Restricted permissions in the merged release manifest
python3 skills/play-permission-declarations/scripts/permission_audit.py app/build/intermediates/merged_manifests/release/AndroidManifest.xml
```

Sample closed test report:

```text
Closed test status on 2026-12-20: 10/12 testers have 14+ continuous days (12 active)
Not met yet. Earliest apply date: 2026-12-23
Buffer: add 3 more tester(s) as a buffer; testers who opt out stop counting
```

Sample permission audit:

```text
[HIGH] ACCESS_BACKGROUND_LOCATION - Location permissions (background)
    Play asks: declaration, a short video of the feature and an in-app prominent disclosure before the prompt
    Alternative: foreground-only location while the feature is visible, or a foreground service
[MEDIUM] READ_MEDIA_IMAGES - Photo and video permissions
    Alternative: Android photo picker (no permission needed)
```

## Install

### Claude Code: plugin marketplace (recommended)

```text
/plugin marketplace add saizul/play-store-publishing-skills
/plugin install play-store-publishing-skills@play-store-publishing-skills
```

Plugin skills are namespaced, e.g. `/play-store-publishing-skills:play-data-safety`. Claude also
picks them up when your request matches a skill's description.

### Claude Code: copy the skills

```bash
git clone https://github.com/saizul/play-store-publishing-skills.git
mkdir -p ~/.claude/skills && cp -r play-store-publishing-skills/skills/* ~/.claude/skills/
```

Each release has one zip per skill and an all-skills zip under
[Releases](https://github.com/saizul/play-store-publishing-skills/releases).

### Codex CLI

```bash
git clone https://github.com/saizul/play-store-publishing-skills.git
mkdir -p ~/.agents/skills && cp -r play-store-publishing-skills/skills/* ~/.agents/skills/
```

[AGENTS.md](AGENTS.md) explains how Codex and other agents should use these skills.

### Any other agent

The skills follow the open [Agent Skills format](https://agentskills.io/specification): a folder
with `SKILL.md`, `scripts/` and `references/`. Every script also works on its own with `--help`.

## Example prompts

- "Should I open a personal or an organization Play Console account for my startup's app?"
- "My client wants to own the app. Set up the account so I can publish without their password."
- "Here is testers.csv. How many more testers do I need and when can I apply for production?"
- "Write the Play Store listing for my Bangla expense tracker, English and Bangla."
- "Scan this Flutter project and tell me what to put in the Data safety form."
- "Play says READ_MEDIA_IMAGES needs a declaration. Can I remove it instead?"
- "Here is the rejection email. Fix plan and reviewer note, please."

## How skills work

At startup the agent loads only each skill's `name` and `description`. When a request matches,
it reads that `SKILL.md` and follows its workflow; `references/` is read only when a step points
to it. Scripts run as normal commands, so their output is exact and repeatable.

## FAQ

**Will these skills submit anything to Play Console for me?**
No. They prepare text, tables and checklists. You submit forms, releases and appeals yourself.

**Is the Data safety mapping complete?**
It is a draft from SDKs and permissions. Your own backend may collect more; each SDK's own Data
safety guidance is the authority for that SDK.

**Do these work for Flutter and React Native apps?**
Yes. The Data safety scan reads `pubspec.yaml` and Gradle files; the permission audit reads any
AndroidManifest.xml, ideally the merged one from the release build.

**Are the numbers (12 testers, 14 days, 30/80/4000) fixed?**
They are the values at the time of writing. The tracker takes `--testers` and `--days`, and the
skills tell the agent to confirm current rules.

## Roadmap

Ideas for new skills and checks (good first contributions):

- `play-iap-subscriptions` - in-app products, subscriptions, base plans and offers checklist
- `play-target-api-upgrade` - behaviour changes when raising targetSdkVersion
- `play-release-notes` - what's new text in several languages from a changelog
- `play-vitals-triage` - crash and ANR clusters from exported Android vitals
- `play-families-policy` - Designed for Families and target audience checks

## Contributing

New checks, SDK mappings, fixtures and fixes are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md):

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
python tools/validate_skills.py && ruff check . && ruff format --check . && pytest
```

Please follow the [Code of Conduct](CODE_OF_CONDUCT.md) and report security issues privately as
described in [SECURITY.md](SECURITY.md). Google Play and Android are trademarks of Google LLC;
this project is independent.

## Author

Built by Saizul Amin - [saizul.com](https://saizul.com/).

## License

[MIT](LICENSE) (c) Saizul Amin
