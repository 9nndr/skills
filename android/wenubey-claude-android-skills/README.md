# claude-android-skills

A collection of [Claude Code](https://claude.com/claude-code) **skills and agents** for building *and shipping* production Android apps with Kotlin, Jetpack Compose, modern testing — and a CI/CD pipeline to Google Play.

Each coding skill teaches Claude a specific pattern — how to write a ViewModel, how to structure a Compose UI test, when to reach for an animation — so it stops drifting and produces code that matches your project's conventions on the first try. The shipping tools take an app from "it builds" to "it's on Google Play": a tag-driven release pipeline, store screenshots generated from the real app, CI failure diagnosis and a pre-release Play policy audit.

Extracted from real production Android code, then sanitized for reuse. The shipping tools were built and tested on [Tally](https://github.com/wenubey/tally), a score-keeping app [live on Google Play](https://play.google.com/store/apps/details?id=com.wenubey.tally).

---

## What's in the box (v0.2)

### Writing code

| Skill | What it does |
|---|---|
| [`wnb-viewmodel-udf`](skills/wnb-viewmodel-udf/SKILL.md) | Enforces the UDF ViewModel contract — single `StateFlow<XxxState>`, sealed `XxxAction`, one `onAction()` entry point, `DispatcherProvider`-based IO. |
| [`wnb-viewmodel-test`](skills/wnb-viewmodel-test/SKILL.md) | The canonical ViewModel unit-test skeleton — `MainDispatcherRule`, `TestDispatcherProvider`, fake repositories, `runTest` + `advanceUntilIdle`, Turbine for `SharedFlow`. |
| [`wnb-compose-ui-test`](skills/wnb-compose-ui-test/SKILL.md) | Semantics-first Compose UI tests — `createComposeRule`, `onNodeWithTag`, no `Thread.sleep`, no hardcoded coordinates. |
| [`wnb-compose-animation`](skills/wnb-compose-animation/SKILL.md) | Decision-aware animation guidance — first asks *should* this UI animate, then picks the right primitive (`animate*AsState`, `AnimatedContent`, `updateTransition`, `Modifier.animate*`). |
| [`wnb-koin-feature-module`](skills/wnb-koin-feature-module/SKILL.md) | Feature-scoped Koin modules — one module per feature, `viewModel { }` bindings, injection over service locators. |

### Shipping to Google Play

| | Name | What it does |
|---|---|---|
| Skill | [`wnb-android-cicd-setup`](skills/wnb-android-cicd-setup/SKILL.md) | Sets up the pipeline: lint, unit and emulator UI tests (Gradle Managed Devices) on every PR; signed bundles from version tags to Play's internal track via Gradle Play Publisher; approved promotion to production; store listing as code. |
| Skill | [`wnb-android-release`](skills/wnb-android-release/SKILL.md) | Checks main is green, proposes the next version and user-facing notes, tags after confirmation, watches the Play upload. |
| Skill | [`wnb-play-store-assets`](skills/wnb-play-store-assets/SKILL.md) | Seeds demo data on an emulator, captures screens in demo mode and frames captioned 1080×1920 store screenshots. |
| Agent | [`wnb-ci-doctor`](agents/wnb-ci-doctor.md) | Finds the root cause of a failed CI or release run with log evidence and the smallest fix; reproduces in a throwaway worktree. |
| Agent | [`wnb-play-policy-check`](agents/wnb-play-policy-check.md) | Audits target API, permissions, Data safety consistency, signing, listing limits and graphics; PASS / WARN / FAIL with evidence. |

Plus an [`AGENTS.md` starter](templates/AGENTS.md.android-starter) for tool-agnostic Android AI guidance (works with Claude Code, Cursor, Aider, and any AGENTS.md-aware agent).

**Skills vs agents:** a skill is a procedure Claude follows in your conversation; an agent runs on its own with its own tools and comes back with a report.

---

## Install

Claude Code discovers skills in `~/.claude/skills/<name>/SKILL.md` (every project) and
`<project>/.claude/skills/<name>/SKILL.md` (one project); agents in the matching `agents/` folders.
`install.sh` links this repo's skills and agents into one of those places — links, not copies, so
`git pull` updates them.

**Every project on your machine:**

```bash
git clone https://github.com/wenubey/claude-android-skills ~/dev/claude-android-skills
~/dev/claude-android-skills/install.sh
```

**One project, pinned to a version** (as a git submodule):

```bash
cd my-android-project
git submodule add https://github.com/wenubey/claude-android-skills .claude/skills-shared
.claude/skills-shared/install.sh --project .
```

Pin with `git -C .claude/skills-shared checkout v0.2.0`; update with
`git submodule update --remote .claude/skills-shared`. Add `--uninstall` to either install command
to remove only the links it created. Start a new Claude Code session afterwards.

**Only some tools:** list their names after the options, e.g. install just the shipping tools
everywhere while keeping the opinionated coding skills per project:

```bash
./install.sh wnb-android-cicd-setup wnb-android-release wnb-play-store-assets wnb-ci-doctor wnb-play-policy-check
```

---

## Per-project settings for the shipping tools

Optional: copy [`config/android-tooling.example.json`](config/android-tooling.example.json) to
`<project>/.claude/android-tooling.json` — module, application id, workflow and job names,
production environment, secret names, version-code formula, listing directory, privacy-policy URL,
store-asset scripts. Without it the tools read `settings.gradle.kts`, `build.gradle.kts` and
`.github/workflows/` instead.

`wnb-play-store-assets` also needs two or three small per-project files in
`<project>/.claude/store-assets/` (capture script, captions, optional seed script); a complete
working example is in [`skills/wnb-play-store-assets/example`](skills/wnb-play-store-assets/example).

**Safety rules the shipping tools follow:** anything that touches Google Play or GitHub settings —
pushing a tag, publishing a listing, approving production — waits for your explicit go-ahead;
secrets go from files straight into GitHub secrets and never appear in chat, commits or logs;
diagnosis and audits are read-only, reproducing failures in a temporary worktree; emulator settings
that get changed are restored.

---

## How skills work (30-second version)

A **skill** is a folder with a `SKILL.md` inside. The file's YAML frontmatter tells Claude *when* to load it. The body tells Claude *what* to do.

```yaml
---
name: wnb-viewmodel-udf
description: Use this skill when writing or reviewing a ViewModel. Enforces StateFlow<XxxState>, sealed XxxAction, onAction() entry point. Triggers on "new viewmodel", "StateFlow", "onAction", "sealed action".
---

# Body: rules, canonical example, common mistakes
```

The **description** is the magnet — Claude only loads the skill when its description matches the current task. So descriptions must include the *exact words users type*.

See [`SKILL_TEMPLATE.md`](SKILL_TEMPLATE.md) for the full authoring format.

---

## License

MIT — see [`LICENSE`](LICENSE). Use these skills in any project, personal or commercial. Attribution appreciated but not required.

---

## Author

Built by [@wenubey](https://github.com/wenubey) while shipping a production Android e-commerce app. Follow along on [LinkedIn](https://www.linkedin.com/) for build-in-public updates.
