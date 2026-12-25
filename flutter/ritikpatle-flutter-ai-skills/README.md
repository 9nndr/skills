# flutter-ai-skills

**A production playbook for Flutter mobile apps, written for AI coding assistants.**
Drop it into your project and Claude Code, Gemini CLI or Cursor build features the way a seasoned
mobile team would: forced updates and maintenance mode before launch, sign-in that refreshes tokens
without logging users out, screens that survive a failed API call, lists that paginate cleanly,
shared links that open the right screen, and releases you can patch over the air.

AI assistants write Flutter code fast. What they don't know is what a **shippable** mobile app
needs, so that knowledge usually arrives one bug report at a time. This repository puts it in
writing: 22 project rules and 37 focused skills, all generic — no app names, no project documents.
Each skill starts with a **Look first** step, so the assistant learns *your* code's conventions
before it changes anything.

[MIT licensed](LICENSE) · works with **Claude Code**, **Gemini CLI** and **Cursor**

---

## Core skills — start here

New to the repo? These twelve cover most of what a production app needs. Everything else is in the
[skill map](#skill-map--in-the-order-an-app-is-built).

| Skill | Why it comes first |
|---|---|
| `app-essentials` | The must-have checklist for a new app or a pre-release audit — start every project here |
| `architecture-mvvm` | The layers and feature folders every other skill builds on |
| `state-management-bloc` | ViewModels as Cubits: states, one-off actions, safe emits |
| `auth-login` | OAuth 2 / PKCE, secure tokens, one queued refresh, one sign-out path |
| `networking-api` | dio, app vs external client, errors mapped to failures, mock vs real data |
| `api-contract-alignment` | Lenient DTOs that survive whatever the backend sends |
| `pagination` | `page` / `per_page`, load-ahead, de-duplication, retry footer |
| `ui-layout-widgets` | Layouts, per-section skeletons, calm error and empty states |
| `shorebird-release` | Over-the-air patches (code and assets), percentage rollouts, release builds |
| `security` | Secrets, safe networking, git hooks, payload and secret scanning |
| `testing` | What to test at each layer, after the feature works |
| `code-quality-review` | Naming, lints and a review process for every change |

Also worth a look early: `splash-launch-gate` (maintenance and forced updates),
`localization-theming`, `http-inspector` (a network inspector that never reaches production) and
`firebase-core-analytics-crashlytics`.

---

## What your app gets

**Launch and updates**
- One native launch screen that matches light/dark, then a short splash while a launch gate checks
  remote config.
- Maintenance mode, a blocking forced update, and an optional update — controlled remotely, without
  shipping a build.
- First-run onboarding (language, optional interests) that Back can never return to.

**Sign-in that doesn't break**
- OAuth 2 / PKCE, tokens in secure storage, rotated refresh tokens saved correctly.
- Proactive refresh just before expiry; on an expired token, in-flight requests are cancelled,
  queued and replayed after **one** refresh from a separate HTTP client — no logout loops, no
  refresh storms.
- When the refresh token itself has expired: one sign-out path clears every user-specific cache and
  stored data, keeps device settings like theme and language, and lands the user on the login
  screen with a short explanation — no stale data, no half-signed-in screens.
- In-app account deletion and a clean logout through the same path.

**Screens that don't crash**
- Every section of a page loads and fails on its own: a fallback, an inline retry, or hidden. No
  red screens, no null crashes, no "0" for data that never arrived.
- Nullable DTOs, defaults in one place, lenient parsing of whatever the backend sends.
- Skeletons, real empty states, pull-to-refresh that keeps data when it fails.

**Lists that scale**
- `page`/`per_page` everywhere, loading ahead of the user, de-duplication, and a retry footer that
  keeps what's already loaded.
- First-page extras (headers, chips) via `include=` on the same endpoint instead of extra APIs.

**Links and notifications that land**
- One link handler for web links, push taps and in-content links.
- Deep links that wait for splash, onboarding and first-run tours instead of skipping them.
- Android App Links and iOS Universal Links, including the files your website must host.

**Built to last**
- Strict MVVM with clean layers, the same folder shape in every feature, dependency injection, and
  `Either<Failure, T>` errors.
- Modular features with one-way dependencies and no cycles: add or remove a feature without
  touching the others.
- A single source of truth for state, data, config and generated files — and a clear rule for the
  copies that must exist (which one wins, how they stay in sync).
- Localization (including runtime language switch), light/dark theming and accessibility as part
  of "done".
- Typed analytics the backend can query, Crashlytics with symbols for every release.

**Ship fast, safely**
- Shorebird over-the-air patches for Dart code and, on releases built with Flutter 3.50.2 or newer,
  images and other assets — with the Flutter-version check, size limits and `--dry-run` spelled out.
- Staged rollouts: every patch goes to 10% of users, then 50%, then 100% as crash reports stay
  quiet, with a rollback if anything breaks and the patch number tagged on crash reports.
- development / staging / production flavors, release signing and versioning, a release checklist.
- Debug tooling that never ships: `net_inspector` (recommended), Alice and other HTTP inspectors
  wired only into development and staging builds, with a CI check that production doesn't
  contain them.
- A repository that resists supply-chain attacks: git hooks, secret and code scanning, and AI
  tooling kept off release branches.

**An assistant that behaves**
- Asks before adding a package, never commits unless told, and finishes with a plain-language
  summary of what changed and whether it can ship as a patch.
- When a rule conflicts with the task it stops and asks, recommending the standard way — never a
  silent exception.

---

## Works with your assistant

| Assistant | Reads | Skills load when |
|---|---|---|
| **Claude Code** | `CLAUDE.md` + `.claude/skills/` | the task matches a skill's description |
| **Gemini CLI** | `GEMINI.md` → `.claude/skills/` | the rules point it to the matching skill |
| **Cursor** | `.cursor/rules/project-rules.mdc` (always) + `skill-<name>.mdc` | the agent picks the rule whose description matches; it attaches that `SKILL.md` |

`SKILLS.md` has all the rules as a one-page checklist, for people and for any other tool.
Step-by-step setup for each assistant is in **[Setup](#setup)** below.

---

## Setup

### Step 1 — Add the files to your project (once, for every assistant)

From your Flutter project's root:

```bash
git clone https://github.com/RitikPatle/flutter-ai-skills.git ../flutter-ai-skills

# Rules, checklist and skills — needed by every assistant
cp -R ../flutter-ai-skills/.claude ../flutter-ai-skills/SKILLS.md .

# Then add the files for the assistant(s) you use:
cp ../flutter-ai-skills/CLAUDE.md .                                 # Claude Code
cp -R ../flutter-ai-skills/.cursor ../flutter-ai-skills/scripts .   # Cursor
cp ../flutter-ai-skills/GEMINI.md .                                 # Gemini CLI
```

Your project should now look like this (only the parts you copied):

```
your_app/
  .claude/skills/        37 skills (used by all three assistants)
  .cursor/rules/         Cursor rules
  scripts/               sync_cursor_rules.py (Cursor)
  CLAUDE.md              Claude Code rules
  GEMINI.md              Gemini CLI rules
  SKILLS.md              one-page checklist
  lib/ …
```

Then:

1. **Adjust the rules** to your team in `CLAUDE.md` (and the same text in `GEMINI.md`): branch
   names, whether you ship with Shorebird, which languages you support. Skills rarely need edits —
   their **Look first** step adapts to your code.
2. **Keep them on your development branch only** (the branch-scope note at the top of `CLAUDE.md`
   explains why); don't merge them into `staging`, `production` or `main`.

### Step 2a — Claude Code

1. Open a terminal in the project root and start Claude Code: `claude`
   (or open the project in the Claude Code VS Code / JetBrains extension or desktop app).
2. Nothing to configure: Claude Code reads `CLAUDE.md` automatically and finds every skill in
   `.claude/skills/`. When a task matches a skill's description, it loads that skill on its own.
3. **Check it works:** ask *"Which project skills can you use?"* — it should list the skills from
   `.claude/skills/`.
4. **Use it:** ask for features as usual. To point it at a skill yourself, name it:
   *"Add pagination to the orders list using the pagination skill."*

### Step 2b — Cursor

1. Open the project folder in Cursor.
2. Cursor loads `.cursor/rules/` automatically:
   - `project-rules.mdc` is **always** applied — the same rules as `CLAUDE.md`.
   - `skill-<name>.mdc` (one per skill) is applied by the **Agent** when your request matches its
     description; it attaches the matching `.claude/skills/<name>/SKILL.md`.
3. **Check it works:** open **Cursor Settings → Rules** — you should see `project-rules` (always)
   and the `skill-…` rules under Project Rules.
4. **Use it:** work in **Agent** mode so skill rules can be picked automatically. To force one,
   mention it in chat, e.g. `@skill-auth-login add sign-in with token refresh`.
5. **After editing `CLAUDE.md` or a skill**, regenerate Cursor's copy:
   `python3 scripts/sync_cursor_rules.py`

### Step 2c — Gemini CLI

1. Open a terminal in the project root and start Gemini CLI: `gemini`
2. Gemini CLI reads `GEMINI.md` from the project root as its context file; the rules tell it to
   open the matching skill in `.claude/skills/` before a task.
3. **Check it works:** run `/memory show` — the rules from `GEMINI.md` should be listed.
   After editing `GEMINI.md`, run `/memory refresh`.
4. **Use it:** ask for features as usual; name a skill to be explicit:
   *"Follow .claude/skills/splash-launch-gate to add a forced-update screen."*

### Good first prompts

- *"Audit this app against the app-essentials skill and list what's missing."*
- *"Add maintenance mode and forced/optional updates following splash-launch-gate."*
- *"Make the product list paginated following the pagination skill."*
- *"Review the last change against the project rules and code-quality-review."*
- *"Plan this patch with the shorebird-release skill: can it ship over the air, and how should I
  roll it out?"*
- *"Add an in-app network inspector for development and staging only, using the http-inspector
  skill."*

### Single source of truth for these files

Edit only the sources; everything else is a copy or generated:

| File | Role | After editing it |
|---|---|---|
| `CLAUDE.md` | **Source** of the rules | copy the change into `GEMINI.md` and the matching line in `SKILLS.md`; run `python3 scripts/sync_cursor_rules.py` |
| `.claude/skills/<name>/SKILL.md` | **Source** of each skill | run `python3 scripts/sync_cursor_rules.py` (only needed when the description changes or a skill is added/removed) |
| `GEMINI.md` | Copy of `CLAUDE.md` (only the "reads this file" line differs) | — |
| `SKILLS.md` | One-page summary of the rules | — |
| `.cursor/rules/*.mdc` | **Generated** by `scripts/sync_cursor_rules.py` — never edit by hand | — |

The same idea applies to your app: see the `single-source-of-truth` skill.

---

## Skill map — in the order an app is built

| Stage | Skills | Libraries / tools |
|---|---|---|
| **1. App baseline** | `app-essentials` · `splash-launch-gate` · `onboarding` · `auth-login` · `app-shell-navigation` · `routing-deep-links` · `push-notifications` · `settings-screen` | remote config, lottie, OAuth 2 / PKCE, flutter_secure_storage, App Links / Universal Links, firebase_messaging, flutter_local_notifications |
| **2. Data, lists and offline** | `networking-api` · `http-inspector` · `api-contract-alignment` · `pagination` · `local-storage` · `remote-config` · `search` · `repeated-api-calls` | dio (+ token interceptors), connectivity_plus, xml, net_inspector / alice / chucker_flutter / talker_dio_logger (dev and staging only), shared_preferences, sqflite, firebase_remote_config |
| **3. Screens and experience** | `ui-layout-widgets` · `localization-theming` · `accessibility-inclusion` · `animations-performance` · `images-video-webview` · `links-sharing-device-info` · `app-tour` | flutter_svg, shimmer, lottie, HTML rendering, gen-l10n, intl, cached_network_image, video_player, chewie, webview_flutter, url_launcher, share_plus, showcaseview |
| **4. Architecture** | `architecture-mvvm` · `state-management-bloc` · `dependency-injection` · `modular-architecture` · `single-source-of-truth` | fpdart, equatable, flutter_bloc, get_it, injectable, build_runner |
| **5. Shipping and platforms** | `firebase-core-analytics-crashlytics` · `flavors-environments` · `android-native` · `ios-native` · `shorebird-release` | firebase_analytics, firebase_crashlytics, BigQuery export, Gradle flavors, Xcode schemes, Shorebird (patches, asset patching, percentage rollouts) |
| **6. Process and quality** | `security` · `testing` · `code-quality-review` · `git-branches-workflow` | gitleaks, Semgrep, git hooks, flutter_test, mocktail, bloc_test, http_mock_adapter, flutter_lints |

Full index with one line per skill: [`.claude/skills/README.md`](.claude/skills/README.md).

---

## The rules

Same order everywhere — `CLAUDE.md`, `GEMINI.md`, `SKILLS.md` and `.cursor/rules/`.

**What every app gets**
1. App essentials — the must-have checklist, applied where it fits.
2. Start-up — launch screen, splash, maintenance and update gate, onboarding.
3. Secure sign-in — OAuth 2, secure token storage, one queued refresh from a separate client.
4. Lenient data and API contracts — nullable DTOs; extend existing endpoints before adding new ones.
5. One failing part never breaks the page.
6. Lists are paginated.
7. Localization, theming and accessibility on every screen.

**How the code is built**
8. Strict MVVM: View → ViewModel → UseCase → Repository → DataSource.
9. Modular and loosely coupled: one-way dependencies, no cycles, features talk through contracts.
10. Single source of truth: one owner per fact; copies that must exist are named, marked and synced.
11. The same feature folder shape everywhere; one public class per file.
12. No new libraries without asking.
13. Sparse comments — only the "why".
14. Use the matching skill and its **Look first** step.

**How it ships**
15. Keep changes Shorebird-patchable (Dart and assets) where possible.
16. Keep the repository secure: hooks on, no secrets, no editor auto-run config.
17. Tests after the feature works; regression tests fail without the fix.

**How the assistant works with the team**
18. Never commit or push unless asked.
19. Don't "verify" by running the app — the developer checks on a device.
20. Finish with a short plain-language summary, including whether it can ship as a patch.
21. Keep the README in step with the code.
22. When a rule conflicts with the task, ask — recommending the standard way — never a silent exception.

---

## Architecture it enforces

```
View (widget) → ViewModel (Cubit) → UseCase → Repository → DataSource
                                      Either<Failure, T>      DTO → Entity

lib/
  core/       network, storage, DI, theme, routing, error, utils
  features/
    <feature>/
      data/          datasources/ models/ repositories/
      domain/        entities/ repositories/ usecases/
      presentation/  pages/ widgets/ view_models/ shimmers/ sheets_n_dialogs/
    shared/          only what 2+ features use
  l10n/       ARB files
```

---

## What's in the repository

```
CLAUDE.md          the rules — read automatically by Claude Code
GEMINI.md          the same rules — read automatically by Gemini CLI
.cursor/rules/     the same rules + one rule per skill — read automatically by Cursor
SKILLS.md          the rules as a one-page checklist
.claude/skills/    37 skills, one folder each (index: .claude/skills/README.md)
scripts/           sync_cursor_rules.py — regenerates .cursor/rules/ from CLAUDE.md and the skills
LICENSE            MIT
```

### Protect the repository too

Pair this with
[flutter-security-wfx-loot-local-prevention](https://github.com/RitikPatle/flutter-security-wfx-loot-local-prevention):
git hooks, Semgrep rules and a GitHub workflow that block the "wfx-loot" repository-poisoning attack,
installed with one command. Its `GUARD_DEV_ONLY_PATHS` setting can also keep these AI files
(including `.cursor/`) off your release branches automatically.

---

## Contributing a skill

Create `.claude/skills/<name>/SKILL.md`:

```markdown
---
name: <name>            # same as the folder
description: What it covers, and "Use when …" — this is how the assistant decides to load it.
---

# Title

## Look first
Where to look in the project to learn its conventions.

## Rules
…
```

Keep it generic (no app names or project documents), short, and end it with the author line. Add
it to `.claude/skills/README.md` and the skill map above, then run
`python3 scripts/sync_cursor_rules.py` to create its Cursor rule.

---

Author: Ritik Patle · Copyright © 2026 Ritik Patle · Free to use under the [MIT License](LICENSE).
